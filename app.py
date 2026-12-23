from datetime import datetime, timedelta, timezone
from pathlib import Path
import os
import streamlit as st

from calculator import APPLIANCES, estimate, plan, usage
from dashboard import dashboard
from assistant_api import answer

st.set_page_config(page_title="Bijli Bill Guard", page_icon="⚡", layout="wide")
st.html(Path(__file__).with_name("style.css"))
today = datetime.now(timezone(timedelta(hours=5))).date()
month_end = (today.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def planner(snapshot):
    allowance = snapshot.get("daily_allowance_kwh", 0)
    st.subheader("Plan your day")
    if not allowance:
        st.info("Enter readings with days and units left to plan your day.")
        return
    st.write(f"Daily budget **{allowance:.2f} kWh**")
    season = st.radio("Season", ["Summer", "Winter", "Other"], horizontal=True,
                      index=1 if today.month in (11, 12, 1, 2) else 0)
    owned = st.multiselect("Appliances you own", list(APPLIANCES))
    st.caption("Only year-round and selected season appliances appear below. Use measured average watts where possible. AC and fridge power varies.")
    reserve = st.number_input("Other essential use (kWh/day)", min_value=0.0, step=0.1)
    devices = {}
    for name in owned:
        watts, active = APPLIANCES[name]
        if active not in ("All", season):
            continue
        a, b, c = st.columns(3)
        count = a.number_input(name + " · quantity", min_value=1)
        power = b.number_input(name + " · average watts", min_value=1, value=watts)
        if name == "Refrigerator":
            reserve += power * count * 24 / 1000
            c.write("Reserved for 24 hours")
            continue
        hours = c.number_input(name + " · desired hours/day", 0.0, 24.0, 1.0, 0.25)
        devices[name] = (count * power / 1000, hours)
    snapshot.update(season=season, essential_kwh=round(reserve, 3), selected=list(devices))
    if reserve > allowance:
        st.warning("Essential use alone exceeds your allowance. Review your unit target.")
    if devices:
        minutes = plan(devices.values(), allowance, reserve)
        rows = []
        total = reserve
        for (name, (kw, hours)), mins in zip(devices.items(), minutes):
            total += kw * mins / 60
            rows.append({"Appliance": name, "Requested hours": hours,
                         "Suggested time per device": f"{mins//60} h {mins%60} min",
                         "Group kWh": round(kw * mins / 60, 3)})
        snapshot["plan"] = rows
        st.table(rows)
        st.write(f"Planned daily use including essentials **{total:.3f} kWh**")
        st.caption("If needed, requested hours are reduced proportionally to share the available units.")


def setting(name):
    try:
        return os.getenv(name) or st.secrets.get(name, "")
    except FileNotFoundError:
        return ""


def chat(snapshot):
    key = setting("OPENAI_API_KEY")
    st.subheader("Ask Bijli")
    st.caption("Hosted AI · Your question and selected context go to OpenAI." if key else
               "Local AI · Ollama on this computer. No API key required.")
    st.write("Ask about your bill, appliance use or ways to save. English and Roman Urdu are welcome.")
    share = st.checkbox("Include my dashboard and appliance summary", value=not bool(key))
    st.caption("Keep names, addresses and bill reference numbers out of chat. AI answers can be wrong.")
    context = snapshot if share else {}
    if st.session_state.get("context") != context:
        st.session_state.context = context.copy()
        st.session_state.history = []
    history = st.session_state.history
    if history and st.button("Clear conversation"):
        history.clear()
    for turn in history:
        with st.chat_message(turn["role"]):
            st.text(turn["content"])
    left, right = st.columns(2)
    suggested = None
    if left.button("Explain my forecast", width="stretch"):
        suggested = "Explain my forecast and how I can stay below my limit."
    if right.button("Fan kitni bijli leta hai?", width="stretch"):
        suggested = "Roman Urdu mein batao, fan kitni bijli leta hai?"
    question = st.chat_input("Ask about electricity…", max_chars=500) or suggested
    if question and question.strip():
        st.chat_message("user").text(question)
        try:
            with st.spinner("Checking your question…"):
                reply = answer(question, history, context, key, setting("BIJLI_MODEL"))
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            st.warning("Hosted AI unavailable. Check model access, API key and quota." if key else
                       "Local AI unavailable. Start Ollama with llama3.2 installed and try again.")
        else:
            history.extend([dict(role="user", content=question), dict(role="assistant", content=reply)])
            del history[:-12]
            st.chat_message("assistant").text(reply)
            if len(history) == 2:
                st.button("Clear conversation", key="first_clear", on_click=history.clear)


brand, mode = st.columns([4, 1], vertical_alignment="center")
brand.html("""<div class="brand"><span class="bolt"></span>
<div>Bijli Bill Guard<small>Islamabad · Home electricity</small></div></div>""")
demo = mode.toggle("Sample data", value=True)
overview, appliances, assistant = st.tabs(["Overview", "Appliances", "Ask Bijli ✦"])
snapshot = {"demo": demo}
with overview:
    summary = st.empty()
    with st.container(key="fields"):
        st.subheader("Meter readings")
        if demo:
            st.caption("Exploring a sample household. Switch off Sample data above to enter your own readings.")
        a, b, c = st.columns(3)
        previous = a.number_input("Previous reading", 0, value=12500 if demo else None, key=f"prev{demo}")
        current = b.number_input("Today’s reading", 0, value=12620 if demo else None, key=f"now{demo}")
        limit = c.number_input("Unit target", 1, value=200, key=f"limit{demo}")
        start = a.date_input("Previous reading date", today-timedelta(days=20) if demo else None,
                             max_value=today, key=f"start{demo}")
        end = b.date_input("Forecast through", today+timedelta(days=10) if demo else month_end,
                           min_value=today, key=f"end{demo}")
        category = c.selectbox("Consumer category", ["Protected", "Unprotected"],
                               index=0 if demo else None, key=f"cat{demo}")
        load = a.number_input("Sanctioned load (kW)", min_value=0.1, value=2.0 if demo else None,
                              step=0.1, key=f"load{demo}", help="Approved load printed on your bill.")
        extras = b.number_input("Taxes & adjustments (Rs)", value=0.0, key=f"extra{demo}")
        c.caption("Use the next meter reading date for a full billing cycle. Enter adjustments manually.")
        if load and load >= 5:
            st.warning("Bill estimates are available only for loads below 5 kW.")
        st.caption("[IESCO · February 2026](https://www.iesco.com.pk/tariff-guide) · Standard residential only. Excludes lifeline, prepaid, solar export and time-of-use billing.")
    if None in (previous, current, start, end):
        summary.info("Enter both readings and the previous reading date to see your forecast.")
    else:
        days = (end-today).days
        try:
            used, average, forecast, allowance = usage(previous, current, (today-start).days, days, limit)
        except ValueError as error:
            summary.error(str(error))
        else:
            snapshot.update(used=used, limit=limit, days_remaining=days, average=round(average, 4),
                            forecast=forecast, daily_allowance_kwh=allowance,
                            start=start.strftime("%d %b %Y"), end=end.strftime("%d %b %Y"),
                            cut_per_day=max(0, average-allowance))
            if category and load and load < 5:
                energy, fixed = estimate(forecast, category, load)
                snapshot.update(energy=energy, fixed=fixed, extras=extras, load_kw=load,
                                applied_rate="Unprotected" if forecast > 200 else category,
                                total=round(energy+fixed+extras, 2))
            with summary.container():
                dashboard(snapshot)
with appliances, st.container(key="devices"):
    planner(snapshot)
with assistant, st.container(key="chat"):
    chat(snapshot)
