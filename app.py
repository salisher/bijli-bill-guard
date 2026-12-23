import streamlit as st
from datetime import date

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