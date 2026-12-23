import streamlit as st
from datetime import date
from tariffs import PROTECTED_RATES, UNPROTECTED_RATES

st.title("⚡ Bijli Bill Guard")

previous_reading = st.number_input("Previous Meter Reading", min_value=0)
current_reading = st.number_input("Current Meter Reading", min_value=0)

if current_reading < previous_reading:
    st.error("Current reading cannot be less than previous reading.")
else:
    units_used = current_reading - previous_reading
    st.metric("Units Consumed", f"{units_used} kWh")

previous_date = st.date_input("Last Meter Reading Date", max_value=date.today())
unit_limit = st.number_input("Monthly Unit Limit", min_value=1, value=200)

days_passed = (date.today() - previous_date).days

if days_passed > 0 and current_reading >= previous_reading:
    daily_average = units_used / days_passed
    st.metric("Average Daily Usage", f"{daily_average:.2f} kWh")
elif days_passed == 0:
    st.info("Select a previous reading date before today.")

if days_passed > 0 and current_reading >= previous_reading:
    forecast = daily_average * 30

    st.metric("Forecasted Consumption", f"{forecast:.2f} kWh")

    if forecast > unit_limit:
        excess = forecast - unit_limit
        st.warning(f"⚠️ You may exceed your limit by {excess:.2f} units.")
    else:
        st.success("✅ You are on track to stay within your limit.")

if current_reading >= previous_reading:
    days_remaining = 30 - days_passed
    units_remaining = unit_limit - units_used

    if units_remaining <= 0:
        st.error("⚠️ You have reached or exceeded your unit limit.")

    elif days_remaining > 0:
        daily_allowance = units_remaining / days_remaining

        st.metric("Days Remaining", days_remaining)
        st.metric("Units Remaining", f"{units_remaining} kWh")
        st.metric("Daily Usage Allowance", f"{daily_allowance:.2f} kWh")

    else:
        st.info("Your estimated billing cycle has ended.")

consumer_type = st.selectbox(
    "Consumer Category",
    ["Protected", "Unprotected"],
    index=None,
    placeholder="Select your category",
    help="Check your electricity bill for your consumer category."
)

if consumer_type and current_reading >= previous_reading:

    if consumer_type == "Protected" and units_used <= 200:
        if units_used <= 100:
            charges = units_used * PROTECTED_RATES[100]
        else:
            charges = (
                100 * PROTECTED_RATES[100]
                + (units_used - 100) * PROTECTED_RATES[200]
            )
    else:
        for limit, rate in UNPROTECTED_RATES.items():
            if units_used <= limit:
                charges = units_used * rate
                break

    st.metric("Estimated Energy Charges", f"Rs. {charges:,.2f}")
    st.caption("Excludes taxes, fixed charges and adjustments.")