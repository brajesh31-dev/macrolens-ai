"""Multi-step onboarding: collects the profile and computes personalized targets."""
from __future__ import annotations

import streamlit as st

from core import database as db
from core import nutrition as N
from core import components as C
from core import i18n
from core.i18n import t, loc

PACES = [0.25, 0.5, 0.75, 1.0]
STEP_NAMES = ["Welcome", "About you", "Your goal", "Your plan"]


def render(p: dict) -> None:
    ss = st.session_state
    ss.setdefault("onb_step", 0)
    step = ss.onb_step
    total = len(STEP_NAMES)

    bars = "".join(f"<i class='{'on' if i <= step else ''}'></i>" for i in range(total))
    C.html(f"<div class='ns-steps'>{bars}</div><div class='ns-step-lbl'>"
           + i18n.tf(f"Step {step + 1} of {total}", f"ধাপ {step + 1} / {total}") + "</div>")

    if step == 0:
        _welcome()
    elif step == 1:
        _about_you()
    elif step == 2:
        _activity_goal()
    elif step == 3:
        _summary(p)


def _next():
    st.session_state.onb_step += 1
    st.rerun()


def _back():
    st.session_state.onb_step -= 1
    st.rerun()


def _welcome():
    C.html(
        "<div style='margin:22px 0 6px'>"
        f"<div class='ns-title' style='font-size:2.5rem;line-height:1.02'>{t('Count what is on your plate.')}</div>"
        f"<div class='ns-lede' style='margin-top:12px;font-size:1.0625rem'>"
        + t("MacroLens AI tracks calories, macros, water and weight. Snap a photo of a meal or "
            "search more than 200 foods, from bhat and dal to burgers.")
        + "</div></div>"
    )
    facts = [
        ("translate", i18n.tf("Works in English and Bangla", "ইংরেজি ও বাংলায় চলে")),
        ("photo_camera", i18n.tf("Log a meal from a photo", "ছবি থেকে খাবার যোগ করুন")),
        ("lock", i18n.tf("No account. Your data stays on this device.",
                         "কোনো অ্যাকাউন্ট নেই। আপনার ডেটা এই ডিভাইসেই থাকে।")),
    ]
    C.html("<div class='ns-surface' style='padding:6px 16px'>" + "".join(
        f"<div style='display:flex;gap:12px;align-items:center;padding:11px 0;"
        f"{'border-top:1px solid var(--line);' if i else ''}'>"
        f"<span style='color:var(--leaf)'>{C.ico(icon)}</span><span>{txt}</span></div>"
        for i, (icon, txt) in enumerate(facts)) + "</div>")
    st.write("")
    if st.button(t("Get started"), type="primary", width="stretch", key="onb_start"):
        _next()


def _about_you():
    d = db.get_profile() or {}
    C.page_header("About you", "Used to work out how many calories your body needs.")
    name = st.text_input(t("Name"), value=d.get("name", ""), placeholder=i18n.tf("e.g. Nadia", "যেমন নাদিয়া"))
    c1, c2 = st.columns(2, wrap=False)
    sex = c1.selectbox(t("Sex"), ["Male", "Female"], format_func=t,
                       index=0 if (d.get("sex") or "Male") == "Male" else 1)
    age = c2.number_input(t("Age"), 13, 100, int(d.get("age") or 28))
    c3, c4 = st.columns(2, wrap=False)
    height = c3.number_input(t("Height (cm)"), 120, 230, int(d.get("height_cm") or 175))
    weight = c4.number_input(t("Weight (kg)"), 35.0, 250.0, float(d.get("weight_kg") or 75.0), 0.1, format="%.1f")

    b1, b2 = st.columns([1, 2], wrap=False)
    if b1.button(t("Back"), width="stretch", key="onb_back1"):
        _back()
    if b2.button(t("Continue"), type="primary", width="stretch", key="onb_next1"):
        db.save_profile({**d, "name": name or "Friend", "sex": sex, "age": int(age),
                         "height_cm": float(height), "weight_kg": float(weight),
                         "onboarded": 0})
        _next()


def _activity_goal():
    d = db.get_profile() or {}
    C.page_header("Your goal", "Pick a goal and how active you usually are.")

    goals = list(N.GOALS.keys())
    goal = st.pills(t("Goal"), goals, default=d.get("goal") or "Lose weight", format_func=t,
                    key="onb_goal", required=True) or "Lose weight"

    acts = list(N.ACTIVITY.keys())
    activity = st.selectbox(t("Activity level"), acts, format_func=t,
                            index=acts.index(d.get("activity") or "Lightly active"))
    st.caption(t(N.ACTIVITY[activity][1]))

    cur_w = float(d.get("weight_kg") or 75.0)
    target = cur_w
    rate = float(d.get("rate_kg_wk") or 0.5)
    if goal in ("Lose weight", "Gain weight", "Build muscle"):
        default_target = d.get("target_weight_kg") or (cur_w + (-5 if goal == "Lose weight" else 5))
        target = st.number_input(t("Target weight (kg)"), 40.0, 250.0, float(default_target), 0.5, format="%.1f")
        rate = st.segmented_control(t("Weekly pace"), PACES, default=rate if rate in PACES else 0.5,
                                    format_func=lambda r: loc(i18n.tf(f"{r:g} kg", f"{r:g} কেজি")),
                                    key="onb_pace", required=True) or 0.5

    b1, b2 = st.columns([1, 2], wrap=False)
    if b1.button(t("Back"), width="stretch", key="onb_back2"):
        _back()
    if b2.button(t("See my plan"), type="primary", width="stretch", key="onb_next2"):
        prof = {**d, "activity": activity, "goal": goal,
                "target_weight_kg": float(target), "rate_kg_wk": float(rate)}
        prof.update(N.build_targets(prof))
        db.save_profile({**prof, "onboarded": 0})
        _next()


def _summary(_):
    d = db.get_profile() or {}
    C.page_header("Your plan", "Worked out from your body and goal. You can change it any time in Settings.")

    goal_key = d.get("goal") or "Maintain"
    cals = d.get("calorie_goal") or 2000
    C.html(
        "<div class='ns-surface' style='text-align:center;padding:22px 16px 18px'>"
        f"<div class='ns-sub'>{i18n.tf('Eat about', 'প্রতিদিন খান প্রায়')}</div>"
        f"<div class='ns-n' style='font-size:4.5rem;line-height:.95;font-weight:600;margin:6px 0 4px'>{C.fmt(cals)}</div>"
        f"<div class='ns-sub'>{i18n.tf('kcal a day to', 'ক্যালরি, লক্ষ্য:')} {t(goal_key).lower() if not i18n.is_bn() else t(goal_key)}</div>"
        "</div>"
    )
    C.stats([
        (t("Protein"), d.get("protein_g") or 0, "g"),
        (t("Carbs"), d.get("carbs_g") or 0, "g"),
        (t("Fat"), d.get("fat_g") or 0, "g"),
        (t("Water"), f"{(d.get('water_goal_ml') or 0):,}", "ml"),
    ])

    pred = N.predict_goal_date(d.get("weight_kg") or 75, d.get("target_weight_kg"),
                               d.get("rate_kg_wk") or 0.5)
    if pred and goal_key != "Maintain":
        weeks, when = pred
        rate = d.get("rate_kg_wk") or 0.5
        C.note(i18n.tf(
            f"At {rate:g} kg a week you could reach <b>{d.get('target_weight_kg'):g} kg</b> in about "
            f"<b>{weeks:g} weeks</b>, around {when.strftime('%d %B %Y')}.",
            f"সপ্তাহে {rate:g} কেজি হারে প্রায় <b>{weeks:g} সপ্তাহে</b> "
            f"<b>{d.get('target_weight_kg'):g} কেজি</b> ছুঁতে পারেন, {when.strftime('%d/%m/%Y')} নাগাদ।"))

    st.write("")
    b1, b2 = st.columns([1, 2], wrap=False)
    if b1.button(t("Back"), width="stretch", key="onb_back3"):
        _back()
    if b2.button(t("Start tracking"), type="primary", width="stretch", key="onb_done"):
        db.save_profile({**d, "onboarded": 1})
        st.session_state.onb_step = 0
        st.session_state.page = "dashboard"
        st.session_state.just_onboarded = True
        st.rerun()
