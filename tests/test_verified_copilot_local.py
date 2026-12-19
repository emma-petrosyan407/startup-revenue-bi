"""Integration check against actual local marts and router, still with no API calls."""
import json
import unittest
from ai_copilot.copilot import BusinessCopilot
from ai_copilot.report_generator import ManagementReportGenerator

class OfflineClient:
    def __init__(self, tool="get_revenue_snapshot", arguments=None):
        self.tool=tool
        self.arguments=arguments or {}
    def generate(self, system, user, max_tokens=1024):
        try:
            payload=json.loads(user)
        except (ValueError,TypeError):
            payload={}
        if isinstance(payload,dict) and "eligible_actions" in payload:
            return json.dumps({"action_ids":list(payload["eligible_actions"])[:2]})
        return json.dumps({"tool":self.tool,"arguments":self.arguments})

class LocalProjectTests(unittest.TestCase):
    def test_revenue(self):
        r=BusinessCopilot(OfflineClient()).ask("Show the latest Buffer revenue snapshot")
        self.assertEqual(r["status"],"success",r["answer"])
        self.assertIn("Buffer",r["answer"])
        self.assertEqual(r["recommendation_mode"],"llm_ranked")
    def test_unit(self):
        r=BusinessCopilot(OfflineClient("get_unit_economics",{"scenario":"Base"})).ask("Show base unit economics")
        self.assertEqual(r["status"],"success",r["answer"])
        self.assertIn("Illustrative scenario",r["answer"])
    def test_retention(self):
        r=BusinessCopilot(OfflineClient("get_retention_strategy",{"strategy":"Profit-Based"})).ask("Show Profit-Based retention strategy")
        self.assertEqual(r["status"],"success",r["answer"])
        self.assertIn("already net of",r["answer"])
    def test_zero_spend(self):
        r=BusinessCopilot(OfflineClient("get_retention_strategy",{"strategy":"No Campaign"})).ask("Show No Campaign")
        self.assertEqual(r["status"],"success",r["answer"])
        self.assertIn("Undefined (zero cost)",r["answer"])
    def test_definition(self):
        r=BusinessCopilot(OfflineClient()).ask("Does net income prove positive cash flow?")
        self.assertEqual(r["status"],"success",r["answer"])
        self.assertIn("does not prove",r["answer"])
    def test_report(self):
        result=ManagementReportGenerator(OfflineClient()).generate()
        self.assertEqual(result["status"],"success")
        self.assertEqual(set(result["recommendation_modes"].values()),{"llm_ranked"})
        self.assertIn("6. Risks and Limitations",result["report"])

if __name__=="__main__":
    unittest.main()
