"""Shared session helpers and the daily-context builder used across views."""
from __future__ import annotations

import streamlit as st

from core import database as db
from core import gamification as g


def go(page: str) -> None:
    """Navigate to a page on the next rerun."""
    st.session_state.page = page
    st.rerun()


def ramadan_on() -> bool:
    return bool(db.get_meta("ramadan_mode", False))


def meals() -> list[tuple[str, str]]:
    """Meal sections + emojis — Ramadan mode swaps to Sehri/Iftar (#11)."""
    if ramadan_on():
        return [("Sehri", "🌙"), ("Iftar", "🌆"), ("Dinner", "🍽️"), ("Snacks", "🍪")]
    return [("Breakfast", "🌅"), ("Lunch", "🌞"), ("Dinner", "🌙"), ("Snacks", "🍪")]


def meal_index_now() -> int:
    """Index into meals() for the current hour, in either meal set."""
    import datetime as dt
    h = dt.datetime.now().hour
    if ramadan_on():
        if h < 6:
            return 0          # Sehri, before dawn
        if 17 <= h < 20:
            return 1          # Iftar, at sunset
        if h >= 20:
            return 2          # Dinner
        return 3              # anything else during the day
    if h < 11:
        return 0
    if h < 15:
        return 1
    if h < 21:
        return 2
    return 3


def meal_now() -> str:
    return meals()[meal_index_now()][0]


def daily_context() -> dict:
    """One dict with everything the dashboard, coach and achievements need."""
    p = db.get_profile() or {}
    totals = db.day_totals()
    water = db.water_today()
    streak = g.current_streak()
    return {
        "profile": p,
        "goal": p.get("goal", "Maintain"),
        "calorie_goal": p.get("calorie_goal", 2000),
        "protein_goal": p.get("protein_g", 120),
        "carbs_goal": p.get("carbs_g", 200),
        "fat_goal": p.get("fat_g", 65),
        "water_goal": p.get("water_goal_ml", 2500),
        "consumed": totals["calories"],
        "remaining": p.get("calorie_goal", 2000) - totals["calories"],
        "protein": totals["protein"], "carbs": totals["carbs"],
        "fat": totals["fat"], "fiber": totals["fiber"], "items": totals["items"],
        "water": water,
        "streak": streak,
        "weight": p.get("weight_kg"),
        "target_weight": p.get("target_weight_kg"),
        "scanned": st.session_state.get("has_scanned", False),
    }


def run_achievement_check() -> None:
    """Evaluate achievements and queue celebrations for newly unlocked ones."""
    ctx = daily_context()
    newly = g.check_achievements(ctx)
    if newly:
        st.session_state.setdefault("pending_celebrations", []).extend(newly)
