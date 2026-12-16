"""Weight tracking: log, trend line with target, prediction, milestones."""
from __future__ import annotations

from datetime import date

import streamlit as st

from core import database as db
from core import nutrition as N
from core import components as C
from core import state as S
from core import i18n
from core.i18n import t, loc


def render(p: dict) -> None:
    C.page_header("Weight", "Weigh in a few times a week. The trend matters more than any single day.")
    prof = db.get_profile() or {}
    weights = db.get_weights()
    target = prof.get("target_weight_kg")

    # ---- log entry ----
    with C.card("log_weight"):
        with st.form("log_weight", clear_on_submit=True, border=False):
            c1, c2 = st.columns([1.2, 1], wrap=False)
            val = c1.number_input(t("Weight (kg)"), 35.0, 300.0,
                                  float(weights[-1]["weight_kg"] if weights else prof.get("weight_kg") or 75.0), 0.1, format="%.1f")
            when = c2.date_input(t("Date"), value=date.today(), max_value=date.today())
            if st.form_submit_button(t("Log weight"), type="primary", width="stretch"):
                db.add_weight(val, when.isoformat())
                S.run_achievement_check()
                st.toast(i18n.tf(f"Logged {val:g} kg", f"{val:g} কেজি লেখা হয়েছে"), icon=":material/check_circle:")
                st.rerun()

    if not weights:
        C.empty("monitor_weight", i18n.tf("No weigh-ins yet", "এখনও কোনো ওজন লেখা হয়নি"),
                t("Log your first weight to start the trend."))
        return

    cur = weights[-1]["weight_kg"]
    start = weights[0]["weight_kg"]
    changed = cur - start
    good = (changed < 0 and prof.get("goal") == "Lose weight") or \
           (changed > 0 and prof.get("goal") in ("Gain weight", "Build muscle"))

    C.stats([
        (t("Current"), f"{cur:g}", "kg"),
        (t("Start"), f"{start:g}", "kg"),
        (t("Change"), f"{'+' if changed >= 0 else '−'}{abs(changed):.1f}", "kg", "good" if good else ""),
        (t("Target"), f"{target:g}" if target else "–", "kg" if target else ""),
    ])

    # ---- weight chart ----
    with C.card("weight_chart"):
        C.card_title("Weight over time", "Each weigh-in against your target")
        dates = [i18n.num(date.fromisoformat(w["log_date"]).strftime("%d/%m")) for w in weights]
        C.weight_progress_chart(dates, [w["weight_kg"] for w in weights], target, p)

    # ---- progress to goal + prediction ----
    if target:
        total_to_go = abs(start - target)
        done = abs(start - cur) if (start - cur) * (start - target) > 0 else 0.0
        pct = min(100, round(done / total_to_go * 100)) if total_to_go else 100
        with C.card("goal"):
            C.card_title("Progress to your target")
            left = abs(cur - target)
            C.html(C.progress(pct / 100)
                   + "<div style='display:flex;justify-content:space-between;margin-top:8px' class='ns-sub'>"
                   + f"<span>{i18n.tf(f'{pct}% of the way', f'{pct}% পথ পেরিয়েছেন')}</span>"
                   + f"<span>{i18n.tf(f'{left:.1f} kg to go', f'আর {left:.1f} কেজি')}</span></div>")
            pred = N.predict_goal_date(cur, target, prof.get("rate_kg_wk") or 0.5)
            if pred:
                weeks, when = pred
                rate = prof.get("rate_kg_wk") or 0.5
                C.html("<div class='ns-sub' style='margin-top:10px;color:var(--ink)'>"
                       + i18n.tf(f"At {rate:g} kg a week you would reach {target:g} kg in about "
                                 f"<b>{weeks:g} weeks</b>, around {when.strftime('%d %B %Y')}.",
                                 f"সপ্তাহে {rate:g} কেজি হারে প্রায় <b>{weeks:g} সপ্তাহে</b> "
                                 f"{target:g} কেজিতে পৌঁছাবেন, {when.strftime('%d/%m/%Y')} নাগাদ।")
                       + "</div>")
            if abs(cur - target) <= 0.3:
                C.note(i18n.tf("You've reached your target weight.", "আপনি লক্ষ্য ওজনে পৌঁছেছেন।"), "good")

    # ---- milestones ----
    if abs(changed) >= 1:
        sign = "−" if changed < 0 else "+"
        chips = "".join(C.pill(loc(f"{sign}{m} kg"), "good", "check")
                        for m in range(1, int(abs(changed)) + 1))
        with C.card("milestones"):
            C.card_title("Milestones", "One for every kilogram since your first weigh-in")
            C.html(f"<div class='ns-pills' style='margin-top:4px'>{chips}</div>")
