"""Management report from validated data, with LLM-ranked approved actions."""
from ai.llm_client import LLMClient
from .assistant import execute_tool
from .analytical_guardrails import ANALYTICAL_RULES
from .verified_output import RECOMMENDATION_PROMPT, render_facts, rank_actions, render_actions
from datetime import date

REPORT_PROMPT = RECOMMENDATION_PROMPT + "\n" + ANALYTICAL_RULES

class ManagementReportGenerator:
    def __init__(self, client=None):
        self.client = client

    def generate(self):
        calls = [
            ("buffer_revenue","get_revenue_snapshot",{},"2. Revenue and Growth"),
            ("modeled_unit_economics","get_unit_economics",{"scenario":"Base"},"3. Unit Economics"),
            ("telco_retention","get_retention_strategy",{"strategy":"Profit-Based"},"4. Customer Retention Economics"),
        ]
        data={}
        sections=[]
        scopes=[]
        for key,tool,args,heading in calls:
            wrapper=execute_tool(tool,args)
            facts, eligible, signals=render_facts(tool,wrapper)
            data[key]=wrapper
            sections.append("## "+heading+"\n\n"+facts.replace("### ","### ",1))
            scopes.append((key,eligible,signals))
        # A failed model configuration must not prevent a verified financial report.
        try:
            if self.client is None:
                self.client=LLMClient()
        except Exception:
            self.client=None
        action_sections=[]
        modes={}
        all_recommendations={}
        for key,eligible,signals in scopes:
            recommendations, mode=rank_actions(self.client,eligible,signals,REPORT_PROMPT)
            modes[key]=mode
            all_recommendations[key]=recommendations
            action_sections.append("#### "+key.replace("_"," ").title()+"\n\n"+render_actions(recommendations,mode,"en").replace("### Recommendations\n\n","",1))
        report=(
            "# Executive Management Report\n\n"
            f"**Report generated:** {date.today().isoformat()}\n\n"
            "## 1. Executive Summary\n\n"
            "This report combines three distinct analytical views: Buffer's selected reported monthly snapshot, an illustrative Buffer unit-economics scenario, and an independent Telco historical retention simulation. The exact validated values and their interpretation are below. No simulated return is presented as realized financial performance.\n\n"
            +"\n\n".join(sections)
            +"\n\n## 5. Business Recommendations\n\n"+"\n\n".join(action_sections)
            +"\n\n## 6. Risks and Limitations\n\n"
            "- Buffer and Telco are independent datasets; do not combine their financial metrics.\n"
            "- The report displays a selected snapshot; the existing monthly dataset supports separate trend analysis subject to methodology comparability.\n"
            "- Scenario assumptions are not observed Buffer CAC, churn or gross margin.\n"
            "- Historical Telco simulation does not establish campaign uplift or causal impact.\n"
            "- Validation verifies tested calculations, not all source accuracy or business assumptions.\n"
            "- The LLM only ranks approved recommendations; financial facts and qualifications are rendered by Python. The fallback is explicitly labeled.\n"
        )
        return {"status":"success","data":data,"report":report,"recommendation_modes":modes,"recommendations":all_recommendations}
