import streamlit as st
st.title("⚡ Bijli Bill Guard")

previous_reading = st.number_input("Previous Meter Reading", min_value=0)
current_reading = st.number_input("Current Meter Reading", min_value=0)

if current_reading < previous_reading:
    st.error("Current reading cannot be less than previous reading.")
else:
    units_used = current_reading - previous_reading
    st.metric("Units Consumed", f"{units_used} kWh")