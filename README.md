# Bijli Bill Guard

A Streamlit electricity planner for Islamabad households. Enter two meter readings, the previous reading date and a unit target. Choose month-end or your next reading date. The forecast assumes the same average daily usage for the remaining days.

## Run locally

With a Python virtual environment active, run `python -m pip install -r requirements.txt` and then `python -m streamlit run app.py`. Run tests with `python -m unittest` or `python -m pytest` if pytest is installed. For Streamlit Community Cloud select app.py as the entry point.

## Estimates

Edit tariffs.py to update the [IESCO residential tariff](https://www.iesco.com.pk/tariff-guide) from February 2026. Only standard non-time-of-use connections below 5 kW are supported. Select the category printed on your bill. The estimate rounds projected units up and uses unprotected rates above 200. It assumes one full month of fixed charges, including at zero usage. Enter taxes and adjustments manually. Check your actual bill for final charges and eligibility.

Edit calculator.py for default appliance ratings. The planner uses average watts, quantity and operating hours. Reserve essential use separately, excluding any appliances already selected. Refrigerator wattage should reflect its full-day average. For cycling appliances use measured consumption when available.

No database or login. Readings are used for the current session.
