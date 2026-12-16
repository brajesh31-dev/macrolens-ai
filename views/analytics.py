"""Nutrition analytics: calorie trends, macro split, protein, consistency calendar."""
from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from core import database as db
from core import components as C
from core import state as S
from core import gamification as gm
from core import i18n
from core.i18n import t, loc

_DAYS_EN = ["M", "T", "W", "T", "F", "S", "S"]
_DAYS_BN = ["সো", "ম", "বু", "বৃ", "শু", "শ", "র"]


def render(p: dict) -> None:
    C.page_header("Analytics", "How your days add up over a week or a month.")

    rng = st.segmented_control(i18n.tf("Range", "সময়সীমা"), ["7 days", "30 days"], default="7 days",
                               label_visibility="collapsed", format_func=t, key="an_range",
                               required=True) or "7 days"
    days = 7 if rng == "7 days" else 30
    data = db.range_totals(days)
    prof = db.get_profile() or {}
    goal = prof.get("calorie_goal") or 2000

    logged_cals = [d["calories"] for d in data if d["calories"] > 0]
    avg = round(sum(logged_cals) / len(logged_cals)) if logged_cals else 0
    on_goal = sum(1 for c in logged_cals if abs(c - goal) <= 150)

    # ---- empty state (#5) ----
    if not logged_cals:
        C.empty("monitoring", i18n.tf("No data yet", "এখনও কোনো ডেটা নেই"),
                i18n.tf("Log a few meals and your trends, macros and streaks will show up here.",
                        "কিছু খাবার লিখুন, তাহলে আপনার ট্রেন্ড, ম্যাক্রো ও স্ট্রিক এখানে দেখা যাবে।"))
        if st.button(t("Add food"), width="stretch", type="primary", key="an_empty_add",
                     icon=":material/add:"):
            st.session_state["diary_open_add"] = True
            S.go("diary")
        return

    C.stats([
        (i18n.tf("Average per day", "দৈনিক গড়"), f"{avg:,}", "kcal"),
        (i18n.tf("Days logged", "যেদিন লিখেছেন"), f"{len(logged_cals)}/{days}"),
        (i18n.tf("Days near your goal", "লক্ষ্যের কাছাকাছি দিন"), on_goal, "", "good" if on_goal else ""),
        (i18n.tf("Best streak", "সেরা স্ট্রিক"), gm.longest_streak(), i18n.tf("days", "দিন")),
    ])

    # ---- calorie trend ----
    labels = [_label(d["log_date"], days) for d in data]
    with C.card("an_cal"):
        C.card_title("Calories", i18n.tf(f"Each day against your {goal:,} kcal goal (dotted line)",
                                         f"প্রতিদিন, আপনার {loc(f'{goal:,}')} ক্যালরির লক্ষ্যের (ডট লাইন) সাথে"))
        C.day_bars(labels, [d["calories"] for d in data], goal, p)

    # ---- macro split (share of calories) ----
    tp = sum(d["protein"] for d in data)
    tc = sum(d["carbs"] for d in data)
    tf = sum(d["fat"] for d in data)
    with C.card("an_split"):
        C.card_title("Where your calories come from", "Share of calories from each macro")
        if tp + tc + tf > 0:
            C.macro_split(tp, tc, tf)
        else:
            st.caption(t("Log some meals to see your macro breakdown."))

    # ---- protein trend ----
    with C.card("an_protein"):
        target = prof.get("protein_g")
        C.card_title("Protein", i18n.tf(f"Grams per day, target {target} g (dotted line)", f"দিনে গ্রাম, লক্ষ্য {target} গ্রাম (ডট লাইন)")
                     if target else "")
        C.trend_line(labels, [d["protein"] for d in data], p, color=p["protein"],
                     target=target, unit=" g")

    # ---- consistency calendar ----
    with C.card("an_heat"):
        C.card_title("Consistency", i18n.tf("The last five weeks", "শেষ পাঁচ সপ্তাহ"))
        _heatmap(goal)
        score = gm.consistency_score(35)
        C.html("<div class='ns-sub' style='margin-top:10px'>"
               + i18n.tf(f"You logged food on {score}% of the last 35 days.",
                         f"শেষ ৩৫ দিনের {loc(str(score))}% দিনে খাবার লিখেছেন।") + "</div>")


def _label(iso: str, days: int) -> str:
    d = date.fromisoformat(iso)
    if days == 7:
        return i18n.tf(d.strftime("%a"), ["সোম", "মঙ্গল", "বুধ", "বৃহঃ", "শুক্র", "শনি", "রবি"][d.weekday()])
    return i18n.num(d.strftime("%d/%m"))


def _heatmap(goal: int) -> None:
    """Calendar of the last five weeks (Monday first). Green means logged and near
    the goal, warm means more than 15% over it, empty means nothing logged."""
    totals = {d["log_date"]: d["calories"] for d in db.range_totals(42)}
    today = date.today()
    start = today - timedelta(days=today.weekday() + 28)        # Monday, four weeks before this week
    heads = _DAYS_BN if i18n.is_bn() else _DAYS_EN
    cells = "".join(f"<div class='d'>{h}</div>" for h in heads)
    for i in range(35):
        d = start + timedelta(days=i)
        if d > today:
            cells += "<div class='c blank'></div>"
            continue
        cal = totals.get(d.isoformat(), 0)
        cls = "c today" if d == today else "c"
        if cal <= 0:
            style = ""
        elif cal > goal * 1.15:
            style = "background:var(--warn)"
        else:
            ratio = min(1.0, cal / goal)
            style = f"background:color-mix(in srgb, var(--leaf) {round(35 + ratio * 65)}%, var(--steel))"
        tip = C.esc(f"{d.isoformat()}: {int(cal)} kcal")
        cells += f"<div class='{cls}' style='{style}' title='{tip}'></div>"
    legend = (f"<div class='ns-legend'><i style='background:var(--steel)'></i>{i18n.tf('Not logged', 'লেখা হয়নি')}"
              f"<i style='background:color-mix(in srgb, var(--leaf) 45%, var(--steel));margin-left:8px'></i>"
              f"<i style='background:var(--leaf)'></i>{i18n.tf('Closer to goal', 'লক্ষ্যের কাছে')}"
              f"<i style='background:var(--warn);margin-left:8px'></i>{i18n.tf('Over by 15%+', '১৫%-এর বেশি')}</div>")
    C.html(f"<div class='ns-heat'>{cells}</div>{legend}")
