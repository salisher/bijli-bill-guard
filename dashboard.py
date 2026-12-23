from math import ceil
import streamlit as st


def dashboard(s):
    used, limit, days = s["used"], s["limit"], s["days_remaining"]
    forecast = s["forecast"]
    hot = forecast > limit
    label = "Over target" if hot else "On track"
    css = "hot" if hot else ""
    remaining = max(0, limit-used)
    if used > limit:
        note = f"You’ve used {used-limit} units beyond your target."
    elif not days:
        note = "Your selected cycle ends today. Update the reading date for your next cycle."
    elif hot:
        note = f"At this pace you’ll go {forecast-limit:.2f} units over. Reduce daily use by {s['cut_per_day']:.2f} kWh to stay within budget."
    else:
        note = f"At this pace you’ll finish {limit-forecast:.2f} units below your target."
    if "total" in s:
        details = "".join(f'<div class="billline">{name}<b>Rs {s[key]:,.2f}</b></div>'
                          for name, key in [("Energy", "energy"), ("Fixed charges", "fixed"), ("Manual adjustments", "extras")])
        total = f"Rs {s['total']:,.2f}"
        caption = f"{ceil(forecast)} units · {s['applied_rate']} rates"
    else:
        total = "—"
        details = ""
        caption = "Enter your category and a load below 5 kW for a standard residential estimate."
    daily = f"{s['daily_allowance_kwh']:.2f}" if days else "—"
    st.html(f"""
    <div class="dash">
      <div class="meter">
        <div class="spread"><span class="eyebrow">{'Sample · ' if s['demo'] else ''}Cycle usage</span><span class="pill {css}">{label}</span></div>
        <div class="big">{used:,} <span>of {limit:,} kWh</span></div>
        <div class="subtle">{s['start']} — {s['end']}</div>
        <div class="bar"><div style="width:{min(100,100*used/limit)}%"></div></div>
        <div class="spread subtle"><span>{remaining:,} units left</span><span>{days} days left</span></div>
        <div class="summary">
          <div><span class="subtle">Daily average</span><strong>{s['average']:.2f}</strong></div>
          <div><span class="subtle">Forecast</span><strong>{forecast:,.1f}</strong></div>
          <div><span class="subtle">Daily budget</span><strong>{daily}</strong></div>
        </div>
      </div>
      <div class="money">
        <div class="spread"><span class="eyebrow">Estimated bill</span><span class="pill">IESCO</span></div>
        <div class="big">{total}</div>
        {details}
        <div class="subtle" style="margin-top:12px">{caption}<br>Taxes included only as entered.</div>
      </div>
    </div><div class="note {css}">{note}</div>""")
