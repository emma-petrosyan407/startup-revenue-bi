"""Render validated analytics; let the LLM rank approved actions, not invent facts."""
import json
import math
import re
from datetime import date

RECOMMENDATION_PROMPT = """You are an analytical recommendation selector.
Choose and rank 1 to 3 action IDs from eligible_actions for the supplied scopes
and qualitative signals. Return ONLY a JSON object {"action_ids":["id", ...]}.
Never return free-form text, financial figures, extra keys or unknown IDs.
The caller renders facts and approved action text separately. Do not equate
a simulated result with actual profit or a model assumption with actual data."""

# Text is deliberately version-controlled. The model chooses eligible IDs only.
ACTIONS = {
    "revenue_history": ("Review the existing monthly revenue series within comparable MRR definitions.", "Изучить имеющийся помесячный ряд выручки в пределах сопоставимой методологии MRR."),
    "income_cash": ("Reconcile accounting net income with operating cash flow before judging cash generation.", "Сверить бухгалтерскую чистую прибыль с операционным денежным потоком."),
    "growth_drivers": ("Use the existing customer-base and ARPU decomposition to investigate growth drivers.", "Использовать существующую декомпозицию по клиентской базе и ARPU для анализа драйверов роста."),
    "validate_inputs": ("Validate churn, CAC and gross-margin assumptions against observed operating data.", "Сверить допущения по оттоку, CAC и марже с фактическими операционными данными."),
    "sensitivity": ("Review existing unit-economics sensitivity scenarios before setting acquisition budgets.", "Изучить существующий анализ чувствительности юнит-экономики до утверждения бюджета привлечения."),
    "acquisition_review": ("Investigate acquisition efficiency and retention before increasing acquisition spend.", "Изучить эффективность привлечения и удержания до увеличения бюджета привлечения."),
    "controlled_pilot": ("Evaluate the modeled targeting policy in a controlled experiment; estimate incremental lift and cost.", "Проверить модель таргетинга контролируемым экспериментом; оценить инкрементальный эффект и затраты."),
    "compare_policies": ("Compare targeting policies under identical cost, effectiveness and budget assumptions.", "Сравнить стратегии таргетинга при одинаковых допущениях о затратах, эффективности и бюджете."),
    "negative_review": ("Re-examine modeled campaign economics before committing any campaign spending.", "Пересмотреть модель экономики кампании до выделения бюджета."),
    "zero_budget": ("Compare a no-campaign baseline with feasible funded strategies; ROI is undefined at zero cost.", "Сравнить отсутствие кампании с допустимыми платными стратегиями; при нулевых затратах ROI не определён."),
}

def language_of(question):
    return "ru" if re.search(r"[А-Яа-яЁё]", question) else "en"

def tr(en, ru, lang):
    return ru if lang == "ru" else en

def unwrap(wrapper, reference=False):
    if not isinstance(wrapper, dict) or not isinstance(wrapper.get("data"), dict):
        raise ValueError("Invalid analytics result")
    validation = wrapper.get("validation", {})
    expected = "REFERENCE" if reference else "PASS"
    if not isinstance(validation, dict) or validation.get("status") != expected:
        raise ValueError("Analytics validation did not pass")
    return wrapper["data"]

def num(value):
    if isinstance(value, bool):
        raise ValueError("Invalid numeric value")
    v = float(value)
    if not math.isfinite(v):
        raise ValueError("Non-finite numeric value")
    return v

def money(value, decimals=2):
    n = num(value)
    return ("-" if n < 0 else "") + f"${abs(n):,.{decimals}f}"

def pct(value):
    return f"{num(value):,.2f}%"

def table(rows, lang):
    return "\n".join([tr("| Metric | Value |", "| Показатель | Значение |", lang), "|---|---:|"] +
                     [f"| {name} | {value} |" for name, value in rows])

def render_facts(tool, wrapper, lang="en"):
    d = unwrap(wrapper)
    t = lambda a,b: tr(a,b,lang)
    if tool == "get_revenue_snapshot":
        rows = [("MRR", money(d["mrr_usd"], 0)), ("ARR", money(d["arr_usd"], 0)),
                (t("Paying customers","Платящие клиенты"), f'{num(d["customers"]):,.0f}'),
                ("ARPU", money(d["arpu_usd"])), (t("Net income","Чистая прибыль"), money(d["net_income_usd"],0))]
        title = f"### Buffer — {d['month']}"
        commentary = t(
            "MRR is normalized monthly recurring revenue, not recognized accounting revenue. ARR is annualized MRR, not realized annual revenue. Net income is accounting profit or loss; it does not establish cash flow. This is a selected monthly snapshot, not a trend estimate. Use the existing monthly series for comparable growth analysis.",
            "MRR — нормализованная ежемесячная регулярная выручка, а не признанная бухгалтерская выручка. ARR — MRR в годовом выражении, а не фактическая годовая выручка. Чистая прибыль не доказывает наличие положительного денежного потока. Это показатели выбранного месяца; динамику нужно проверять по существующему помесячному ряду.")
        commentary += "\n\n" + t("MRR methodology: ", "Методология MRR: ") + str(d["mrr_definition"]).replace("_", " ")
        signals = ["reported_snapshot", "methodology_comparability_required", "net_income_nonnegative" if num(d["net_income_usd"])>=0 else "net_income_negative"]
        eligible = ["revenue_history","growth_drivers","income_cash"]
    elif tool == "get_unit_economics":
        rows = [("ARPU", money(d["arpu_usd"])), ("CAC", money(d["cac_usd"])), ("LTV", money(d["ltv_usd"])),
                ("LTV/CAC", f'{num(d["ltv_cac_ratio"]):.2f}×'),
                (t("Simple payback (months)","Простой срок окупаемости (мес.)"), f'{num(d["payback_months"]):.2f}'),
                (t("Gross margin","Валовая маржа"), pct(num(d["gross_margin"])*100)),
                (t("Monthly churn","Месячный отток"), pct(num(d["monthly_churn"])*100))]
        title = t("### Buffer — modeled unit economics: ", "### Buffer — сценарная юнит-экономика: ") + str(d["scenario"])
        commentary = t(
            "Illustrative scenario, not observed company unit economics. LTV is modeled lifetime gross profit; churn, CAC and margin are assumptions. LTV/CAC of 3× is a heuristic, not evidence of financial health. Simple payback equals CAC divided by monthly gross profit per customer; churn does not directly enter this calculation.",
            "Иллюстративный сценарий, а не фактическая юнит-экономика компании. LTV — модельная пожизненная валовая прибыль; отток, CAC и маржа — допущения. LTV/CAC в 3× — ориентир, а не доказательство финансовой устойчивости. Простой срок окупаемости равен CAC, делённому на месячную валовую прибыль на клиента; отток напрямую в эту формулу не входит.")
        signals = ["illustrative_scenario", "ratio_at_least_heuristic" if num(d["ltv_cac_ratio"])>=3 else "ratio_below_heuristic"]
        eligible = ["validate_inputs","sensitivity","acquisition_review"] if num(d["ltv_cac_ratio"])>=3 else ["acquisition_review","validate_inputs","sensitivity"]
    elif tool == "get_retention_strategy":
        cost = num(d["campaign_cost_usd"])
        profit = num(d["simulated_profit_usd"])
        if cost < 0:
            raise ValueError("Negative campaign cost")
        if cost == 0:
            roi = t("Undefined (zero cost)", "Не определён (нулевые затраты)")
        else:
            stated = num(d["simulated_roi_pct"])
            if not math.isclose(stated, profit/cost*100, rel_tol=1e-5, abs_tol=.02):
                raise ValueError("ROI reconciliation failed")
            roi = pct(stated)
        rows = [(t("Targeted customers","Целевые клиенты"), f'{num(d["targeted_customers"]):,.0f}'),
                (t("Campaign cost","Затраты кампании"), money(cost)),
                (t("Simulated net profit","Симулированная чистая прибыль"), money(profit)),
                (t("Simulated ROI","Симулированный ROI"),roi),
                (t("Churn coverage","Охват оттока"),pct(d["churn_coverage_pct"]))]
        title = t("### Telco — historical simulation: ", "### Telco — историческая симуляция: ") + str(d["strategy"])
        commentary = t(
            "Simulated net profit is already net of campaign cost (do not subtract cost twice). Positive ROI does not prove a realized financial return. Churn coverage means the share of actual churners included in targeting, not the share of churn prevented. The modeled intervention is not causal evidence or measured uplift. Telco and Buffer are separate datasets.",
            "Симулированная чистая прибыль уже за вычетом затрат на кампанию (повторно вычитать их нельзя). Положительный ROI не доказывает фактическую доходность. Охват оттока — доля фактически ушедших клиентов, попавших в таргетинг, а не доля предотвращённого оттока. Симуляция не является причинным доказательством или измеренным uplift. Telco и Buffer — разные наборы данных.")
        signals = ["historical_simulation", "zero_cost" if cost==0 else ("positive_simulated_profit" if profit>0 else "nonpositive_simulated_profit")]
        eligible = (["zero_budget","compare_policies"] if cost==0 else
                    ["negative_review","compare_policies","controlled_pilot"] if profit<=0 else
                    ["controlled_pilot","compare_policies"])
    else:
        raise ValueError("Unsupported financial tool")
    source = str(d.get("source", "unspecified"))
    result = f"{title}\n\n{table(rows,lang)}\n\n{commentary}\n\n" + t("Source: ", "Источник: ") + source
    result += "\n" + t("Validation: PASS (tested calculations, not proof of source truth).", "Валидация: PASS (проверенные расчёты, не доказательство достоверности первоисточника).")
    return result, eligible, signals

def rank_actions(client, eligible, signals, prompt=RECOMMENDATION_PROMPT, lang="en"):
    eligible = list(dict.fromkeys(eligible))
    fallback = eligible[:3]
    mode = "llm_ranked"
    try:
        # Only approved action descriptions and qualitative flags leave this module.
        payload = {"eligible_actions": {k:ACTIONS[k][0] for k in eligible}, "signals": signals}
        raw = client.generate(prompt, json.dumps(payload, ensure_ascii=False), max_tokens=512)
        if not isinstance(raw, str):
            raise ValueError("Invalid model response")
        raw = raw.strip()
        if raw.startswith("```"):
            raw = re.sub(r"^\x60{3}(?:json)?\s*|\s*\x60{3}$", "", raw, flags=re.I)
        response = json.loads(raw)
        if not isinstance(response,dict) or set(response)!={"action_ids"}:
            raise ValueError("Invalid schema")
        ids = response["action_ids"]
        if not isinstance(ids,list) or not 1<=len(ids)<=3 or any(not isinstance(k,str) or k not in eligible for k in ids) or len(set(ids))!=len(ids):
            raise ValueError("Invalid action IDs")
    except Exception:
        ids = fallback
        mode = "rules_fallback"
    recommendations = [{"id":k,"text":ACTIONS[k][lang=="ru"]} for k in ids]
    return recommendations, mode

def render_actions(recommendations, mode, lang):
    heading = tr("Recommendations", "Рекомендации", lang)
    note = tr("LLM-ranked approved actions", "Допустимые действия, приоритизированные LLM", lang) if mode=="llm_ranked" else tr("Rules-based fallback (LLM selection unavailable or invalid)", "Резервный порядок по правилам (выбор LLM недоступен или некорректен)", lang)
    return "### "+heading+"\n\n"+note+"\n\n"+"\n".join(f"{i}. {item['text']}" for i,item in enumerate(recommendations,1))

# Definitions are policy text, independent of the model's arithmetic.
DEFINITIONS = {
    "MRR": ("Monthly recurring revenue, normalized to a month; not recognized accounting revenue.", "Нормализованная ежемесячная регулярная выручка; не признанная бухгалтерская выручка."),
    "ARR": ("Annualized recurring revenue (12 × MRR); not realized annual revenue.", "Годовой эквивалент регулярной выручки (12 × MRR); не фактическая годовая выручка."),
    "ARPU": ("Average recurring revenue per paying customer: MRR divided by paying customers for the same scope.", "Средняя регулярная выручка на платящего клиента: MRR / число платящих клиентов в той же совокупности."),
    "LTV": ("Modeled lifetime gross profit per customer, conditional on margin and churn assumptions.", "Модельная пожизненная валовая прибыль на клиента, зависит от допущений о марже и оттоке."),
    "CAC": ("Customer acquisition cost; in the Buffer scenarios it is an assumption, not an observed company metric.", "Стоимость привлечения клиента; в сценариях Buffer это допущение, а не фактический показатель компании."),
    "LTV_CAC": ("LTV divided by CAC; a 3× ratio is a heuristic, not proof of financial health.", "LTV / CAC; значение 3× — ориентир, а не доказательство финансовой устойчивости."),
    "PAYBACK": ("Simple CAC payback: CAC divided by monthly gross profit per customer. Churn does not directly enter this formula.", "Простой срок окупаемости CAC: CAC / месячная валовая прибыль на клиента. Отток напрямую не входит в формулу."),
    "CHURN": ("Share of customers lost during a specified period, relative to the population at risk.", "Доля ушедших клиентов за заданный период относительно клиентской базы под риском оттока."),
    "NET_INCOME": ("Net income is accounting profit after expenses. Positive net income does not prove positive cash flow; cash flow measures actual cash movements.", "Чистая прибыль — бухгалтерская прибыль после расходов. Положительная чистая прибыль не доказывает положительный денежный поток; денежный поток отражает движения денежных средств."),
    "CASH_FLOW": ("Cash flow measures actual cash inflows and outflows; positive accounting net income does not prove positive cash flow.", "Денежный поток отражает фактические поступления и выплаты; положительная бухгалтерская прибыль не доказывает положительный денежный поток."),
    "RETENTION_PROFIT": ("Simulated net retention profit is a modeled result after campaign cost, not realized profit or proof of causal impact. Do not deduct campaign cost twice.", "Симулированная чистая прибыль от удержания — модельный результат после затрат, а не фактическая прибыль или доказанный причинный эффект. Не вычитайте затраты дважды."),
    "RETENTION_ROI": ("Simulated net profit divided by campaign cost × 100%; undefined at zero cost. It is not realized ROI.", "Симулированная чистая прибыль / затраты кампании × 100%; при нулевых затратах не определён. Это не фактический ROI."),
    "CHURN_COVERAGE": ("Share of actual churners included in the targeted group. Churn coverage is not prevented churn, measured uplift, or proof of a causal effect.", "Доля фактически ушедших клиентов, включённых в целевую группу. Охват оттока не равен предотвращённому оттоку, измеренному uplift или причинному эффекту."),
}
ALIASES = {"ROI":"RETENTION_ROI", "LTV/CAC":"LTV_CAC","LTV / CAC":"LTV_CAC","LTV TO CAC":"LTV_CAC","PAYBACK_PERIOD":"PAYBACK", "CAC_PAYBACK":"PAYBACK","SIMULATED_PROFIT":"RETENTION_PROFIT","SIMULATED_ROI":"RETENTION_ROI","CHURN_RATE":"CHURN","GROSS_PROFIT_LTV":"LTV"}
def canonical_metric(metric):
    raw = str(metric).strip().upper()
    return ALIASES.get(raw, ALIASES.get(raw.replace(" ","_"), raw.replace(" ","_").replace("-","_")))

def conceptual_metric(question):
    q = question.casefold()
    if (("net income" in q or "чист" in q and "прибыл" in q) and ("cash flow" in q or "денежн" in q and "поток" in q)):
        return "NET_INCOME"
    if ("simulat" in q and "profit" in q and any(s in q for s in ("actual","real","causal","cost","subtract"))) or ("симулир" in q and "прибыл" in q and any(s in q for s in ("фактич","реаль","затрат"))):
        return "RETENTION_PROFIT"
    if ("churn coverage" in q and any(s in q for s in ("mean","definition","prevent","saved","equal","causal","what is"))) or ("охват" in q and "отток" in q and any(s in q for s in ("знач","предотвращ","равно","означ"))):
        return "CHURN_COVERAGE"
    return None

def render_definition(metric, wrapper, lang):
    d = unwrap(wrapper, reference=True)
    if metric not in DEFINITIONS:
        raise ValueError("Unknown metric")
    return "### "+metric.replace("_"," ")+"\n\n"+DEFINITIONS[metric][lang=="ru"]+"\n\n"+tr("Reference definition; not a new numerical calculation.", "Справочное определение; не новый числовой расчёт.", lang)
