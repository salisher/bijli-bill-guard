# Bijli Bill Guard

A Streamlit electricity planner for Islamabad households. Enter two meter readings, the previous reading date and a unit target. Choose month-end or your next reading date. The forecast assumes the same average daily usage for the remaining days.

## Run locally

With a Python virtual environment active, run `python -m pip install -r requirements.txt` and then `python -m streamlit run app.py`. Run tests with `python -m unittest` or `python -m pytest` if pytest is installed. For Streamlit Community Cloud select app.py as the entry point.

## Estimates

Edit tariffs.py to update the [IESCO residential tariff](https://www.iesco.com.pk/tariff-guide) from February 2026. Only standard non-time-of-use connections below 5 kW are supported. Select the category printed on your bill. The estimate rounds projected units up and uses unprotected rates above 200. It assumes one full month of fixed charges, including at zero usage. Enter taxes and adjustments manually. Check your actual bill for final charges and eligibility.

Edit calculator.py for default appliance ratings. The planner uses average watts, quantity and operating hours. Reserve essential use separately, excluding any appliances already selected. Refrigerator wattage should reflect its full-day average. For cycling appliances use measured consumption when available.

No database or login. Readings are used for the current session.

## Dashboard and Ask Bijli

Switch off Sample data for your own readings. Forecast and charges come from Python. The AI can explain the numbers, but may make mistakes. Check amounts against the dashboard. The optional summary includes calculated usage, billing details and selected appliances, excluding raw meter readings. Changing the shared summary resets the chat.

For local chat start Ollama with llama3.2 installed. The app calls 127.0.0.1:11434 by default. Run Streamlit from this directory to load the theme. For a hosted deployment configure OPENAI_API_KEY in Streamlit secrets. The hosted default is gpt-5.4-mini. BIJLI_MODEL optionally overrides the model. Never commit keys. Hosted questions and recent conversation go to OpenAI, with dashboard sharing off by default. API usage may cost money. Limit access and configure spending controls before public use.
