"""Natural-language routing, validated data retrieval and constrained LLM recommendations."""
from ai.llm_client import LLMClient
from .router import route_question
from .assistant import execute_tool
from .analytical_guardrails import ANALYTICAL_RULES
from .verified_output import (
    RECOMMENDATION_PROMPT, DEFINITIONS, canonical_metric, conceptual_metric,
    language_of, render_definition, render_facts, rank_actions, render_actions, tr,
)

SYSTEM_PROMPT = RECOMMENDATION_PROMPT + "\n" + ANALYTICAL_RULES
FINANCIAL_TOOLS = {"get_revenue_snapshot", "get_unit_economics", "get_retention_strategy"}
PARAMETERS = {"get_revenue_snapshot":{"month"}, "get_unit_economics":{"scenario"}, "get_retention_strategy":{"strategy"}, "get_metric_definition":{"metric"}}

class BusinessCopilot:
    def __init__(self, client=None):
        self.client = client

    def _client(self):
        if getattr(self,"client",None) is None:
            self.client = LLMClient()
        return self.client

    def ask(self, question):
        lang = language_of(question) if isinstance(question,str) else "en"
        def rejected(status, text):
            return {"status":status,"question":question,"tool":"unsupported","arguments":{},"data":{},"answer":text,"recommendation_mode":"not_applicable"}
        if not isinstance(question,str) or not question.strip() or len(question)>2000:
            return rejected("unsupported",tr("Enter a question of 1–2000 characters.","Введите вопрос длиной 1–2000 символов.",lang))
        try:
            direct = conceptual_metric(question)
            route = {"tool":"get_metric_definition","arguments":{"metric":direct}} if direct else route_question(question,client=self._client())
            tool = route.get("tool")
            if tool not in PARAMETERS:
                return rejected("unsupported",tr("Supported: a Buffer monthly snapshot, an illustrative unit-economics scenario, a Telco retention simulation, or a metric definition.","Доступны: показатели Buffer за месяц, сценарная юнит-экономика, симуляция удержания Telco или определение метрики.",lang))
            arguments = route.get("arguments",{})
            if not isinstance(arguments,dict) or set(arguments)-PARAMETERS[tool] or any(not isinstance(v,str) for v in arguments.values()):
                raise ValueError("Invalid tool arguments")
            if tool=="get_metric_definition":
                metric = canonical_metric(arguments.get("metric",""))
                if metric not in DEFINITIONS:
                    return rejected("unsupported",tr("This metric is not in the reference catalog.","Этой метрики нет в справочнике.",lang))
                arguments = {"metric":metric}
                data=execute_tool(tool,arguments)
                answer=render_definition(metric,data,lang)
                recommendations, mode=[], "not_applicable"
            else:
                data=execute_tool(tool,arguments)
                facts, eligible, signals=render_facts(tool,data,lang)
                recommendations,mode=rank_actions(self._client(),eligible,signals,SYSTEM_PROMPT,lang)
                answer=facts+"\n\n"+render_actions(recommendations,mode,lang)
            return {"status":"success","question":question,"tool":tool,"arguments":arguments,"data":data,"answer":answer,"recommendations":recommendations,"recommendation_mode":mode}
        except Exception:
            return rejected("error",tr("The request could not be completed safely. Check the requested period, application configuration and data validation.","Не удалось безопасно выполнить запрос. Проверьте период, конфигурацию приложения и валидацию данных.",lang))
