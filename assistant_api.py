"""Question answering. No tools, filesystem access or executable model output."""
import json
from urllib.request import Request, urlopen
from tariffs import PROTECTED_RATES, UNPROTECTED_RATES, PROTECTED_FIXED, UNPROTECTED_FIXED

LOCAL = "http://127.0.0.1:11434/api/chat"
HOSTED = "https://api.openai.com/v1/chat/completions"


def answer(question, history, summary, key="", model=""):
    q = question.lower()
    prefix = "Sample data: " if summary.get("demo") else ""

    bill_terms = ["bill", "bil kitna", "estimated cost"]
    budget_terms = [
        "daily budget", "daily allowance", "units per day",
        "roz kitne unit", "rozana kitne unit",
        "daily kitne unit", "roz kitni bijli"
    ]

    if any(term in q for term in bill_terms) and any(
        term in q for term in budget_terms
    ):
        if "total" in summary and "daily_allowance_kwh" in summary:
            return (
                f"{prefix}Estimated bill: Rs {summary['total']:,.2f}\n"
                f"Daily budget: {summary['daily_allowance_kwh']:.2f} kWh/day"
            )
    rules = """You are Bijli, a concise household electricity guide for Islamabad.
Answer only electricity and bill questions. Match English, Urdu or Roman Urdu.
Answer in up to 80 words. Never ask for identifiers. Do not give wiring or repair
instructions. For dangerous equipment advise contacting qualified help.
Use the supplied Python results exactly. Never invent readings, rates, taxes,
eligibility, or live information. Say when information is missing.
One unit = 1 kWh. Units = watts x hours x quantity / 1000.
February 2026 IESCO estimates only, standard non-TOU residential under 5 kW.
Each table maps upper unit bound to rate. Protected first 100 units get first rate,
next 100 second rate. Above 200 use unprotected rate on all units.
Fixed charge = applicable monthly rate times sanctioned kW.
Use only the CURRENT snapshot for personal numbers. If demo, say sample data.
STRICT RULES:
- Money is always expressed in Rs.
- Electricity consumption is always expressed in kWh.
- Daily allowance and daily average are expressed in kWh/day.
- Forecast means total predicted consumption for the entire billing cycle.
- Never confuse remaining units with forecasted consumption.
- Never calculate or change supplied numerical results.
- Clearly distinguish estimated bills from actual bills.
- If the user is within their target, acknowledge it.
- Never recommend unnecessary consumption reductions.
"""
    tables = dict(protected=PROTECTED_RATES, unprotected=UNPROTECTED_RATES,
                  fixed_protected=PROTECTED_FIXED, fixed_unprotected=UNPROTECTED_FIXED)
    summary = summary.copy()
    for field in ("total", "energy", "fixed", "extras"):
        if field in summary:
            label = "estimated bill" if field == "total" else field + " charge"
            summary[label] = f"Rs {summary.pop(field):,.2f}"
    for field in ("used", "limit", "average", "forecast", "daily_allowance_kwh", "cut_per_day"):
        if field in summary:
            summary[field] = f"{summary[field]:.2f} kWh"
    system = rules + json.dumps(tables) + "\nCURRENT snapshot: " + json.dumps(summary)
    messages = [{"role": "system", "content": system}] + history[-4:] + [
        {"role": "user", "content": question[:500]}]
    payload = dict(messages=messages, stream=False)
    headers = {"Content-Type": "application/json"}
    if key:
        payload.update(model=model or "gpt-5.4-mini", max_completion_tokens=600, store=False)
        headers["Authorization"] = "Bearer " + key
    else:
        payload.update(model=model or "llama3.2", options=dict(num_ctx=4096, num_predict=220, temperature=0.15))
    req = Request(HOSTED if key else LOCAL, json.dumps(payload).encode(), headers)
    with urlopen(req, timeout=90) as response:
        data = json.load(response)
    message = data["choices"][0]["message"] if key else data["message"]
    reply = (message.get("content") or "").strip()
    if not reply:
        raise ValueError("Empty response")
    return reply
