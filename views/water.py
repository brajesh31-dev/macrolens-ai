"""Water tracking: one-tap logging, today's glass, custom amounts, weekly history."""
from __future__ import annotations

from datetime import date

import streamlit as st

from core import database as db
from core import components as C
from core import state as S
from core import i18n
from core.i18n import t, loc


def render(p: dict) -> None:
    C.page_header("Water", "Tap a glass size each time you drink.")
    prof = db.get_profile() or {}
    goal = prof.get("water_goal_ml") or 2500
    have = db.water_today()
    pct = round(have / max(1, goal) * 100)

    with C.card("water_today"):
        glasses = round(have / 250)
        sub = i18n.tf(f"{pct}% of your goal, about {glasses} {'glass' if glasses == 1 else 'glasses'}",
                      f"লক্ষ্যের {pct}%, প্রায় {glasses} গ্লাস")
        C.html(
            "<div style='display:flex;align-items:center;gap:22px;padding:4px 2px'>"
            f"<div class='ns-glass'>{C.glass(have, goal, width=96, uid='page')}</div>"
            f"<div style='min-width:0'><div class='ns-sub'>{t('Today')}</div>"
            f"<div class='ns-n' style='font-size:3.5rem;line-height:.95;font-weight:600'>{C.fmt(have)}</div>"
            f"<div class='ns-sub'>{i18n.tf(f'of {C.fmt(goal)} ml', f'{C.fmt(goal)} মিলির মধ্যে')}</div>"
            f"<div class='ns-sub' style='margin-top:8px'>{sub}</div></div></div>"
        )

    if have >= goal:
        C.note(t("You've reached today's water goal."), "good")

    # ---- one-tap quick adds ----
    C.section("Add a glass")
    q = st.columns(4, wrap=False, gap="small")
    for col, ml in zip(q, (150, 250, 500, 750)):
        if col.button(loc(f"{ml} ml"), width="stretch", key=f"wq_{ml}"):
            db.add_water(ml)
            S.run_achievement_check()
            st.rerun()

    # ---- custom amount ----
    with st.expander(t("Other amount")):
        c1, c2 = st.columns([3, 1.4], wrap=False, vertical_alignment="bottom")
        amt = c1.number_input(i18n.tf("Amount (ml)", "পরিমাণ (মিলি)"), 50, 2000, 300, 50)
        if c2.button(t("Add"), width="stretch", type="primary", key="w_custom"):
            db.add_water(int(amt))
            S.run_achievement_check()
            st.rerun()
    if have > 0 and st.button(t("Reset today"), type="tertiary", key="w_reset", icon=":material/restart_alt:"):
        db.reset_water_today()
        st.rerun()

    # ---- weekly history ----
    with C.card("water_week"):
        C.card_title("Last 7 days", i18n.tf(f"Dotted line: your {C.fmt(goal)} ml goal", f"ডট লাইন: আপনার {C.fmt(goal)} মিলির লক্ষ্য"))
        data = db.water_range(7)
        labels = [i18n.tf(date.fromisoformat(d["log_date"]).strftime("%a"),
                          ["সোম", "মঙ্গল", "বুধ", "বৃহঃ", "শুক্র", "শনি", "রবি"][date.fromisoformat(d["log_date"]).weekday()])
                  for d in data]
        C.day_bars(labels, [d["amount_ml"] for d in data], goal, p, unit="ml", colour=p["water"], height=190)
