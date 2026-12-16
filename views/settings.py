"""Settings: profile, goals, theme, AI connection, data export, privacy, legal."""
from __future__ import annotations

import json

import streamlit as st

from core import database as db
from core import nutrition as N
from core import ai
from core import components as C
from core import i18n
from core.i18n import t, loc

PACES = [0.25, 0.5, 0.75, 1.0]
TEXT_SIZES = [1.0, 1.12, 1.25]


def render(p: dict) -> None:
    C.page_header("Settings")
    prof = db.get_profile() or {}

    # ---------------- Profile & goals ----------------
    with st.expander(t("Profile and goal"), expanded=True, icon=":material/person:"):
        with st.form("profile_form", border=False):
            name = st.text_input(t("Name"), prof.get("name", ""))
            c1, c2 = st.columns(2, wrap=False)
            sex = c1.selectbox(t("Sex"), ["Male", "Female"], format_func=t,
                               index=0 if (prof.get("sex") or "Male") == "Male" else 1)
            age = c2.number_input(t("Age"), 13, 100, int(prof.get("age") or 28))
            c3, c4 = st.columns(2, wrap=False)
            height = c3.number_input(t("Height (cm)"), 120, 230, int(prof.get("height_cm") or 175))
            weight = c4.number_input(t("Weight (kg)"), 35.0, 250.0, float(prof.get("weight_kg") or 75.0), 0.1, format="%.1f")
            acts = list(N.ACTIVITY.keys())
            activity = st.selectbox(t("Activity"), acts, format_func=t,
                                    index=acts.index(prof.get("activity") or "Lightly active"))
            goal = st.selectbox(t("Goal"), list(N.GOALS.keys()), format_func=t,
                                index=list(N.GOALS).index(prof.get("goal") or "Maintain"))
            c5, c6 = st.columns(2, wrap=False)
            target = c5.number_input(t("Target weight (kg)"), 40.0, 250.0,
                                     float(prof.get("target_weight_kg") or weight), 0.5, format="%.1f")
            _rate = float(prof.get("rate_kg_wk") or 0.5)
            rate = c6.selectbox(t("Pace"), PACES, index=PACES.index(_rate) if _rate in PACES else 1,
                                format_func=lambda r: loc(i18n.tf(f"{r:g} kg a week", f"সপ্তাহে {r:g} কেজি")))
            recompute = st.checkbox(t("Recalculate calorie and macro targets"), value=True)
            if st.form_submit_button(t("Save profile"), type="primary", width="stretch"):
                new = {**prof, "name": name, "sex": sex, "age": int(age),
                       "height_cm": float(height), "weight_kg": float(weight),
                       "activity": activity, "goal": goal,
                       "target_weight_kg": float(target), "rate_kg_wk": float(rate),
                       "onboarded": 1}
                if recompute:
                    new.update(N.build_targets(new))
                db.save_profile(new)
                st.toast(i18n.tf("Profile saved", "প্রোফাইল সেভ হয়েছে"), icon=":material/check_circle:")
                st.rerun()

    # ---------------- Manual target override ----------------
    with st.expander(t("Daily targets"), icon=":material/track_changes:"):
        st.caption(t("Set your own numbers here. Saving the profile with “Recalculate” turned on "
                     "replaces them."))
        with st.form("targets_form", border=False):
            cal = st.number_input(i18n.tf("Calories (kcal)", "ক্যালরি"), 1000, 6000, int(prof.get("calorie_goal") or 2000), 10)
            t1, t2, t3 = st.columns(3, wrap=False)
            pg = t1.number_input(i18n.tf("Protein (g)", "প্রোটিন (গ্রাম)"), 0, 400, int(prof.get("protein_g") or 120))
            cg = t2.number_input(i18n.tf("Carbs (g)", "কার্বস (গ্রাম)"), 0, 700, int(prof.get("carbs_g") or 200))
            fg = t3.number_input(i18n.tf("Fat (g)", "ফ্যাট (গ্রাম)"), 0, 300, int(prof.get("fat_g") or 65))
            wg = st.number_input(i18n.tf("Water (ml)", "পানি (মিলি)"), 500, 6000, int(prof.get("water_goal_ml") or 2500), 50)
            if st.form_submit_button(t("Save targets"), type="primary", width="stretch"):
                db.save_profile({**prof, "calorie_goal": int(cal), "protein_g": int(pg),
                                 "carbs_g": int(cg), "fat_g": int(fg), "water_goal_ml": int(wg),
                                 "onboarded": 1})
                st.toast(i18n.tf("Targets saved", "লক্ষ্য সেভ হয়েছে"), icon=":material/check_circle:")
                st.rerun()

    # ---------------- Appearance ----------------
    with st.expander(t("Appearance"), icon=":material/palette:"):
        ss = st.session_state
        ss["theme_choice"] = "dark" if C.get_mode() == "dark" else "light"
        st.segmented_control(t("Theme"), ["light", "dark"], key="theme_choice", required=True,
                             format_func=lambda m: t("Light") if m == "light" else t("Dark"),
                             on_change=_save_theme)

        scale = float(db.get_meta("text_scale", 1.0) or 1.0)
        ss["text_size_choice"] = min(TEXT_SIZES, key=lambda v: abs(v - scale))
        st.segmented_control(i18n.tf("Text size", "লেখার আকার"), TEXT_SIZES, key="text_size_choice",
                             required=True, on_change=_save_text_size,
                             format_func=lambda v: {1.0: t("Normal"), 1.12: t("Large"), 1.25: t("Larger")}[v])

        # Ramadan mode (#11)
        rmd = bool(db.get_meta("ramadan_mode", False))
        new_rmd = st.toggle(i18n.tf("Ramadan mode", "রমজান মোড"), value=rmd, key="ramadan_toggle")
        if new_rmd != rmd:
            db.set_meta("ramadan_mode", new_rmd)
            st.rerun()
        st.caption(i18n.tf("Groups meals as Sehri, Iftar, Dinner and Snacks and adds a note about water.",
                           "খাবারগুলো সেহরি, ইফতার, রাতের খাবার ও হালকা নাশতায় ভাগ করে এবং পানির কথা মনে করিয়ে দেয়।"))

    # ---------------- AI connection ----------------
    with st.expander(t("AI model"), icon=":material/smart_toy:"):
        cfg = ai.get_config()
        if cfg["managed"]:
            st.caption(i18n.tf("AI connection managed by the server.", "এআই সংযোগ সার্ভার থেকে নিয়ন্ত্রিত হয়।"))
            if st.button(t("Test connection"), key="ai_test"):
                _test_connection(cfg["host"], cfg["api_key"], cfg["chat_model"])
        else:
            st.markdown(i18n.tf(
                "Connect an **[Ollama](https://ollama.com)** account (cloud) or your own server to "
                "recognise foods in photos and to ask the coach anything. Without one, photo scans "
                "are estimates and the coach answers from your numbers.",
                "ছবিতে খাবার চিনতে এবং কোচকে যেকোনো প্রশ্ন করতে একটি **[Ollama](https://ollama.com)** "
                "অ্যাকাউন্ট (ক্লাউড) বা নিজের সার্ভার যুক্ত করুন। না করলে ছবি স্ক্যান আনুমানিক হিসাব দেয় "
                "আর কোচ আপনার হিসাব থেকে উত্তর দেয়।"))
            host = st.text_input(t("Host"), cfg["host"])
            key = st.text_input(t("API key"), cfg["api_key"], type="password",
                                help=i18n.tf("Create one at ollama.com, under Settings and then Keys. "
                                             "Avoid entering keys on shared deployments.",
                                             "ollama.com-এ Settings, তারপর Keys থেকে তৈরি করুন। "
                                             "শেয়ার করা অ্যাপে কী দেবেন না।"))
            c1, c2 = st.columns(2, wrap=False)
            vmodel = c1.text_input(i18n.tf("Vision model", "ভিশন মডেল"), cfg["vision_model"])
            cmodel = c2.text_input(i18n.tf("Chat model", "চ্যাট মডেল"), cfg["chat_model"])
            b1, b2 = st.columns(2, wrap=False)
            if b1.button(t("Save AI settings"), type="primary", width="stretch", key="ai_save"):
                db.set_meta("ai_config", {"host": host, "api_key": key,
                                          "vision_model": vmodel, "chat_model": cmodel})
                st.toast(i18n.tf("AI settings saved", "এআই সেটিংস সেভ হয়েছে"), icon=":material/check_circle:")
                st.rerun()
            if b2.button(t("Test connection"), width="stretch", key="ai_test"):
                _test_connection(host, key, cmodel)
        status = (i18n.tf("connected", "যুক্ত আছে") if cfg["enabled"]
                  else i18n.tf("offline answers (no key)", "অফলাইন উত্তর (কী নেই)"))
        st.caption(f"{i18n.tf('Status:', 'অবস্থা:')} {status}")

    # ---------------- My custom foods ----------------
    with st.expander(t("My foods"), icon=":material/bookmark:"):
        customs = db.get_custom_foods()
        if not customs:
            st.caption(i18n.tf("Foods you create in the diary (under Custom, with “Keep in My foods” "
                               "ticked) appear here and in search.",
                               "ডায়েরিতে (নিজের খাবার অংশে, “আমার খাবার-এ রাখুন” চিহ্নিত রেখে) তৈরি খাবার "
                               "এখানে ও খোঁজায় দেখা যাবে।"))
        for i, f in enumerate(customs):
            with st.container(key=f"row_cf{i}"):
                cc1, cc2 = st.columns([7, 1], wrap=False, vertical_alignment="center")
                cc1.markdown(C.food_row(f, 1, size=40, macros=False), unsafe_allow_html=True)
                if cc2.button(i18n.tf(f"Delete {f['name']}", f"{f['name']} মুছুন"), key=f"ib_delcf_{i}",
                              icon=":material/delete:"):
                    db.delete_custom_food(f["name"])
                    st.rerun()

    # ---------------- Data & privacy ----------------
    with st.expander(t("Data and privacy"), icon=":material/shield:"):
        st.markdown(i18n.tf(
            "Logs are stored on the app host (`data/macrolens-ai.db`) and shared by all visitors.",
            "সব তথ্য অ্যাপের হোস্টে (`data/macrolens-ai.db`) থাকে এবং সব ব্যবহারকারী তা দেখতে পারেন।"))
        export = json.dumps(db.export_all(), indent=2, default=str)
        st.download_button(i18n.tf("Export my data (JSON)", "আমার ডেটা রপ্তানি করুন (JSON)"), export,
                           file_name="macrolens-ai-export.json", mime="application/json",
                           width="stretch", icon=":material/download:", on_click="ignore",
                           key="export_json")

        C.html(f"<div class='ns-h2' style='margin-top:14px'>{t('Delete data')}</div>")
        if st.checkbox(t("I understand this cannot be undone"), key="danger"):
            d1, d2 = st.columns(2, wrap=False)
            if d1.button(t("Clear all logs"), width="stretch", key="wipe_logs"):
                db.wipe_logs()
                st.toast(i18n.tf("All logs cleared", "সব লগ মুছে ফেলা হয়েছে"), icon=":material/check_circle:")
                st.rerun()
            if d2.button(t("Reset everything"), width="stretch", key="wipe_all"):
                db.wipe_everything()
                st.session_state.clear()
                st.rerun()
            st.caption(i18n.tf("Clearing logs keeps your profile and settings. Resetting deletes "
                               "everything and starts setup again.",
                               "লগ মুছলে প্রোফাইল ও সেটিংস থেকে যায়। রিসেট করলে সবকিছু মুছে "
                               "আবার শুরু থেকে সেটআপ হবে।"))

    # ---------------- Legal ----------------
    with st.expander(t("Privacy policy and terms"), icon=":material/description:"):
        st.markdown(i18n.tf(
            """
**Privacy.** MacroLens AI stores data on the app host. All visitors share one database.
Live AI requests can include photos, messages and nutrition context.

**Health disclaimer.** MacroLens AI provides estimates for general wellness and education.
It is **not** medical advice. Calorie and macro figures (especially AI photo estimates)
are approximations. Consult a qualified professional before making significant dietary
or health changes.

**Terms.** Provided "as is", without warranty. You are responsible for verifying the
accuracy of logged information.
            """,
            """
**গোপনীয়তা।** MacroLens AI অ্যাপের হোস্টে তথ্য রাখে। সবাই একই ডেটাবেস ব্যবহার করেন।
এআই সেবায় ছবি, বার্তা ও পুষ্টির তথ্য পাঠানো হতে পারে।

**স্বাস্থ্য সতর্কতা।** MacroLens AI সাধারণ সুস্থতা ও শিক্ষার জন্য আনুমানিক হিসাব দেয়। এটি
চিকিৎসা পরামর্শ **নয়**। ক্যালরি ও ম্যাক্রোর হিসাব (বিশেষত এআই ছবির অনুমান) আনুমানিক।
বড় কোনো খাদ্যাভ্যাস বা স্বাস্থ্যগত পরিবর্তনের আগে বিশেষজ্ঞের পরামর্শ নিন।

**শর্তাবলি।** "যেমন আছে" ভিত্তিতে, কোনো ওয়ারেন্টি ছাড়া। লেখা তথ্যের সঠিকতা যাচাইয়ের
দায়িত্ব আপনার।
            """))
        st.caption(i18n.tf("MacroLens AI v1.0, a local-first nutrition tracker",
                           "MacroLens AI v1.0, একটি লোকাল-ফার্স্ট পুষ্টি ট্র্যাকার"))


def _save_theme() -> None:
    db.set_meta("theme", "dark" if st.session_state.get("theme_choice") == "dark" else "light")


def _save_text_size() -> None:
    db.set_meta("text_scale", float(st.session_state.get("text_size_choice") or 1.0))


def _test_connection(host, key, model):
    if not key:
        st.warning(i18n.tf("Add an API key first. Without one the app uses offline answers.",
                           "আগে একটি এপিআই কী দিন। কী ছাড়া অ্যাপ অফলাইন উত্তর দেয়।"))
        return
    try:
        import requests
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.post(f"{host.rstrip('/')}/api/chat",
                          headers=headers,
                          json={"model": model, "stream": False,
                                "messages": [{"role": "user", "content": "Reply with: OK"}]},
                          timeout=30)
        r.raise_for_status()
        st.success(i18n.tf(f"Connected. {model} replied.", f"যুক্ত হয়েছে। {model} উত্তর দিয়েছে।"))
    except Exception as e:
        st.error(i18n.tf(f"Couldn't connect: {type(e).__name__}: {e}",
                         f"যুক্ত করা যায়নি: {type(e).__name__}: {e}"))
