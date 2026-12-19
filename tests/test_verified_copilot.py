"""Offline regression tests: no network, credentials, or customer records required."""
import json
import unittest
from unittest.mock import patch
from ai_copilot.copilot import BusinessCopilot
from ai_copilot.report_generator import ManagementReportGenerator
from ai_copilot.verified_output import rank_actions, render_facts

def wrap(data, status="PASS"):
    return {"data":data,"validation":{"status":status,"checks_passed":3}}

REVENUE = wrap({"dataset":"Buffer","month":"2025-11","mrr_usd":100000,"arr_usd":1200000,"customers":4000,"arpu_usd":25,"net_income_usd":-1234,"mrr_definition":"immediate_cancellation","source":"revenue_growth_mart.csv"})
UNIT = wrap({"scenario":"Base","arpu_usd":25,"cac_usd":100,"ltv_usd":250,"ltv_cac_ratio":2.5,"payback_months":5,"gross_margin":.8,"monthly_churn":.08,"source":"unit_economics_mart.csv"})
RETENTION = wrap({"dataset":"Telco","strategy":"Profit-Based","targeted_customers":123,"campaign_cost_usd":1000,"simulated_profit_usd":900,"simulated_roi_pct":90,"churn_coverage_pct":60,"source":"retention_backtest_mart.csv"})
MARTS = {"get_revenue_snapshot":REVENUE,"get_unit_economics":UNIT,"get_retention_strategy":RETENTION,"get_metric_definition":wrap({"definition":"reference"},"REFERENCE")}
class MockClient:
    def __init__(self, answer=None):
        self.answer=answer
        self.calls=[]
    def generate(self, system, user, max_tokens=1024):
        self.calls.append(user)
        if self.answer is not None:
            return self.answer
        payload=json.loads(user)
        return json.dumps({"action_ids":list(payload["eligible_actions"])[::-1][:2]})

def run_ask(tool,args,question,wrapper=None,client=None):
    c=client or MockClient()
    with patch("ai_copilot.copilot.route_question",return_value={"tool":tool,"arguments":args}), patch("ai_copilot.copilot.execute_tool",return_value=wrapper or MARTS[tool]):
        return BusinessCopilot(c).ask(question)

class TestVerifiedCopilot(unittest.TestCase):
    def test_dynamic_revenue(self):
        r=run_ask("get_revenue_snapshot",{"month":"2025-11"},"Show revenue")
        self.assertEqual(r["status"],"success")
        for s in ["2025-11","$100,000","$1,200,000","4,000","-$1,234","not recognized accounting revenue","does not establish cash flow"]:
            self.assertIn(s,r["answer"])
        self.assertNotIn("1,947,103",r["answer"])
    def test_modeled_unit(self):
        r=run_ask("get_unit_economics",{"scenario":"Base"},"Show unit economics")
        for s in ["2.50×","$250.00","8.00%","Illustrative scenario","churn does not directly"]:
            self.assertIn(s,r["answer"])
    def test_retention_semantics(self):
        r=run_ask("get_retention_strategy",{},"Show strategy")
        for s in ["$900.00","$1,000.00","90.00%","123","not the share of churn prevented","already net of"]:
            self.assertIn(s,r["answer"])
    def test_zero_cost(self):
        row=dict(RETENTION["data"],strategy="No Campaign",campaign_cost_usd=0,simulated_profit_usd=0,simulated_roi_pct=None,churn_coverage_pct=0,targeted_customers=0)
        facts,eligible,_=render_facts("get_retention_strategy",wrap(row))
        self.assertIn("Undefined (zero cost)",facts)
        self.assertIn("zero_budget",eligible)
    def test_negative_roi(self):
        row=dict(RETENTION["data"],simulated_profit_usd=-100,simulated_roi_pct=-10)
        facts,eligible,_=render_facts("get_retention_strategy",wrap(row))
        self.assertIn("-$100.00",facts)
        self.assertIn("-10.00%",facts)
        self.assertIn("negative_review",eligible)
    def test_bad_roi_rejected(self):
        with self.assertRaises(ValueError):
            render_facts("get_retention_strategy",wrap(dict(RETENTION["data"],simulated_roi_pct=123)))
    def test_failed_validation_rejected(self):
        r=run_ask("get_revenue_snapshot",{},"Revenue",wrap(REVENUE["data"],"FAIL"))
        self.assertEqual(r["status"],"error")
        self.assertNotIn("$100,000",r["answer"])
    def test_ai_rank(self):
        client=MockClient()
        r=run_ask("get_revenue_snapshot",{},"Revenue",client=client)
        self.assertEqual(r["recommendation_mode"],"llm_ranked")
        self.assertEqual(r["recommendations"][0]["id"],"income_cash")
        self.assertNotIn("100000",client.calls[0])
    def test_injected_numbers_never_rendered(self):
        r=run_ask("get_revenue_snapshot",{},"Revenue",client=MockClient('{"action_ids":["income_cash"],"fake_fact":"$99999999"}'))
        self.assertEqual(r["recommendation_mode"],"rules_fallback")
        self.assertNotIn("99999999",r["answer"])
    def test_unknown_id(self):
        actions,mode=rank_actions(MockClient('{"action_ids":["pretend_profit"]}'),["income_cash"],[])
        self.assertEqual(mode,"rules_fallback")
        self.assertEqual(actions[0]["id"],"income_cash")
    def test_duplicate_id(self):
        _,mode=rank_actions(MockClient('{"action_ids":["income_cash","income_cash"]}'),["income_cash"],[])
        self.assertEqual(mode,"rules_fallback")
    def test_concepts_without_llm(self):
        client=MockClient()
        with patch("ai_copilot.copilot.route_question",side_effect=AssertionError("LLM route forbidden")), patch("ai_copilot.copilot.execute_tool",return_value=MARTS["get_metric_definition"]):
            c=BusinessCopilot(client)
            for q,phrase in [("Does net income prove positive cash flow?","does not prove"),("Does simulated profit equal actual profit?","not realized profit"),("Does churn coverage mean prevented churn?","not prevented churn")]:
                result=c.ask(q)
                self.assertEqual(result["status"],"success")
                self.assertIn(phrase,result["answer"])
        self.assertEqual(client.calls,[])
    def test_russian(self):
        r=run_ask("get_unit_economics",{},"Покажи юнит-экономику")
        self.assertIn("Иллюстративный сценарий",r["answer"])
    def test_unknown_tool(self):
        with patch("ai_copilot.copilot.route_question",return_value={"tool":"run_arbitrary_sql","arguments":{}}),patch("ai_copilot.copilot.execute_tool") as execute:
            r=BusinessCopilot(MockClient()).ask("DROP TABLE")
        self.assertEqual(r["status"],"unsupported")
        execute.assert_not_called()
    def test_report_single_source_of_truth(self):
        with patch("ai_copilot.report_generator.execute_tool",side_effect=lambda tool,args:MARTS[tool]):
            result=ManagementReportGenerator(MockClient()).generate()
        self.assertEqual(result["status"],"success")
        for phrase in ["$100,000","4,000","$250.00","$900.00","90.00%","independent Telco","6. Risks and Limitations"]:
            self.assertIn(phrase,result["report"])
        self.assertEqual(set(result["recommendation_modes"].values()),{"llm_ranked"})
    def test_report_fallback(self):
        with patch("ai_copilot.report_generator.execute_tool",side_effect=lambda tool,args:MARTS[tool]):
            result=ManagementReportGenerator(MockClient("not JSON")).generate()
        self.assertEqual(result["status"],"success")
        self.assertEqual(set(result["recommendation_modes"].values()),{"rules_fallback"})
        self.assertIn("Rules-based fallback",result["report"])

if __name__=="__main__":
    unittest.main()
