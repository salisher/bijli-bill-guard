from datetime import datetime, timedelta, timezone
from math import ceil

import streamlit as st
from calculator import APPLIANCES, estimate, plan, usage

st.set_page_config(page_title="Bijli Bill Guard", page_icon="⚡", layout="wide")
today = datetime.now(timezone(timedelta(hours=5))).date()
st.caption("ISLAMABAD   /   IESCO     •     " + today.strftime("%d %B %Y"))
st.title("⚡ Bijli Bill Guard")
st.write("Track your meter, forecast your bill and plan your daily electricity use.")

with st.container(border=True):
    a, b, c = st.columns(3)
    previous = a.number_input("Previous meter reading", min_value=0, value=None)
    current = b.number_input("Today's meter reading", min_value=0, value=None)
    limit = c.number_input("Unit limit", min_value=1, value=200)
    start = a.date_input("Last reading date", value=None, max_value=today)
    month_end = (today.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    end = b.date_input("Forecast through", value=month_end, min_value=today)
    c.caption("Defaults to month-end. Use your next meter reading date for a billing cycle estimate.")

if None in (previous, current, start, end):
    st.info("Enter both readings and the last reading date to see your forecast.")
    st.stop()

days = (end - today).days
try:
    used, average, forecast, allowance = usage(
        previous, current, (today - start).days, days, limit
    )
except ValueError as error:
    st.error(str(error))
    st.stop()

a, b, c, d = st.columns(4)
a.metric("Units used", f"{used:,} kWh", border=True)
b.metric("Daily average", f"{average:.2f} kWh", border=True)
c.metric("Forecast", f"{forecast:,.2f} kWh", border=True)
d.metric("Daily allowance", f"{allowance:.2f} kWh" if days else "Cycle ended", border=True)
st.progress(min(used / limit, 1.0), text=f"{max(0, limit-used)} of {limit} units left · {days} days remaining")
if used > limit:
    st.error(f"Already {used-limit} units over your limit.")
elif forecast > limit:
    st.warning(f"At this pace you’ll exceed your limit by {forecast-limit:.2f} units. "
               f"Cut daily use by {average-allowance:.2f} kWh to stay within budget.")
elif used == limit:
    st.warning("You’ve reached your unit limit.")
else:
    st.success(f"On track to finish {limit-forecast:.2f} units below your limit.")

bill, planner = st.tabs(["Bill estimate", "Appliance planner"])
with bill:
    st.subheader("Estimated bill · " + end.strftime("%d %b"))
    st.caption("Standard residential connections under 5 kW only. Excludes lifeline, prepaid, solar export and time-of-use billing.")
    a, b, c = st.columns(3)
    category = a.selectbox("Consumer category", ["Protected", "Unprotected"], index=None)
    load = b.number_input("Sanctioned load (kW)", min_value=0.1, value=None, step=0.1,
                          help="Use the approved load printed on your bill.")
    extras = c.number_input("Taxes and adjustments (Rs)", value=0.0,
                            help="Enter an estimated total manually. Use a negative value for a net credit.")
    if load is not None and load >= 5:
        st.warning("This estimator only supports loads below 5 kW.")
    elif category and load:
        energy, fixed = estimate(forecast, category, load)
        if category == "Protected" and forecast > 200:
            st.warning("Forecast exceeds 200 units. This estimate uses unprotected rates.")
        a.metric("Energy charges", f"Rs {energy:,.2f}")
        b.metric("Monthly fixed charges", f"Rs {fixed:,.2f}")
        c.metric("Estimated total" if extras else "Estimated subtotal", f"Rs {energy+fixed+extras:,.2f}")
        st.caption(f"Based on {ceil(forecast)} units rounded up and one full monthly fixed charge. "
                   "Taxes and adjustments are included only as entered. Actual bills may vary.")
    else:
        st.info("Choose your category and enter the sanctioned load from your bill.")
    st.caption("[IESCO tariff guide](https://www.iesco.com.pk/tariff-guide) · February 2026 rates")

with planner:
    st.subheader("Plan a day within your limit")
    if not days or not allowance:
        st.info("No daily allowance remains for this cycle. Adjust the target or forecast date to explore another plan.")
        st.stop()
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
        st.table(rows)
        st.write(f"Planned daily use including essentials **{total:.3f} kWh**")
        st.caption("If needed, requested hours are reduced proportionally to share the available units.")
