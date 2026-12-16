"""
MacroLens AI — AI-powered, local-first calorie & nutrition tracker.

Single-file router for a mobile-first Streamlit app. Run with:
    streamlit run app.py
"""
from __future__ import annotations

import os

import streamlit as st

st.set_page_config(
    page_title="MacroLens AI",
    page_icon=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "icon.png"),
    layout="centered",
    initial_sidebar_state="collapsed",
    menu_items={"about": "MacroLens AI: a local-first calorie and nutrition tracker in English and Bangla."},
)

from core import database as db          # noqa: E402
from core import components as C         # noqa: E402
from core import i18n                    # noqa: E402
from core.i18n import t                  # noqa: E402
from views import (                      # noqa: E402
    onboarding, dashboard, diary, scan, analytics,
    weight, water, coach, achievements, settings,
)

# Primary nav: (page_key, material-icon, label). The centre item (Scan) is drawn as a round button.
PRIMARY_NAV = [
    ("dashboard", ":material/data_usage:", "Today"),
    ("diary", ":material/menu_book:", "Diary"),
    ("scan", ":material/photo_camera:", "Scan"),
    ("coach", ":material/forum:", "Coach"),
    ("more", ":material/more_horiz:", "More"),
]
SECONDARY = {"analytics", "weight", "water", "achievements", "settings", "more"}

RENDERERS = {
    "dashboard": dashboard.render, "diary": diary.render, "scan": scan.render,
    "coach": coach.render, "analytics": analytics.render, "weight": weight.render,
    "water": water.render, "achievements": achievements.render,
    "settings": settings.render,
}


def main() -> None:
    db._conn()                                   # ensure schema exists
    palette = C.inject_theme()                   # paint design system
    st.session_state.setdefault("page", "dashboard")

    # an old ?p=home link (the previous wordmark) still lands on Today
    if st.query_params.get("p") == "home":
        st.session_state.page = "dashboard"
        st.query_params.clear()

    _topbar()                                    # persistent top bar (name, language, theme)

    # ---- onboarding gate ----
    if not db.is_onboarded():
        onboarding.render(palette)
        return

    _celebrations()

    page = st.session_state.page
    if page == "more":
        _more_menu()
    else:
        RENDERERS.get(page, dashboard.render)(palette)

    _nav(page)


def _topbar() -> None:
    """Fixed top bar: the app name (goes to Today), then the language and theme switches."""
    with st.container(key="ns_topbar"):
        c1, c2, c3 = st.columns([5, 2.1, 0.9], vertical_alignment="center", wrap=False, gap="small")
        with c1:
            if st.button("MacroLens AI", key="brand", type="tertiary",
                         help=i18n.tf("Go to Today", "আজকের পাতায় যান")):
                if db.is_onboarded() and st.session_state.get("page") != "dashboard":
                    st.session_state.page = "dashboard"
                    st.rerun()
        with c2:
            _lang_toggle()
        with c3:
            _theme_toggle()


def _lang_toggle() -> None:
    """One tap switches English ⇄ Bangla. The button names the language it switches to."""
    label = "বাংলা" if i18n.get_lang() == "en" else "English"
    if st.button(label, key="lang_toggle",
                 help="Switch language / ভাষা বদলান"):
        i18n.toggle_lang()
        st.rerun()


def _theme_toggle() -> None:
    """One tap switches light ⇄ dark. The icon shows the theme it switches to."""
    mode = C.get_mode()
    to_dark = mode != "dark"
    label = i18n.tf("Dark theme", "ডার্ক থিম") if to_dark else i18n.tf("Light theme", "লাইট থিম")
    if st.button(label, key="theme_toggle",
                 icon=":material/dark_mode:" if to_dark else ":material/light_mode:",
                 help=label):
        db.set_meta("theme", "dark" if to_dark else "light")
        st.rerun()


def _celebrations() -> None:
    if st.session_state.pop("just_onboarded", False):
        st.toast(i18n.tf("Your plan is ready. Log a meal to get started.",
                         "আপনার প্ল্যান তৈরি। শুরু করতে একটি খাবার যোগ করুন।"),
                 icon=":material/check_circle:")
    pending = st.session_state.pop("pending_celebrations", [])
    if pending:
        C.celebrate(pending)


def _more_menu() -> None:
    C.page_header("More")
    tiles = [
        ("analytics", ":material/monitoring:", "Analytics", "Calories, macros and streaks over time"),
        ("weight", ":material/monitor_weight:", "Weight", "Log weigh-ins and see when you'll reach your target"),
        ("water", ":material/water_drop:", "Water", "Today's glasses and the last 7 days"),
        ("achievements", ":material/military_tech:", "Achievements", "Your level, streaks and badges"),
        ("settings", ":material/settings:", "Settings", "Profile, targets, appearance, AI and your data"),
    ]
    for key, icon, title, sub in tiles:
        # the italic part is restyled as a second, quieter line (see theme.py)
        if st.button(f"{t(title)} *{t(sub)}*", icon=icon, width="stretch", key=f"more_{key}"):
            st.session_state.page = key
            st.rerun()


def _nav(active: str) -> None:
    with st.container(key="ns_nav"):
        cols = st.columns(len(PRIMARY_NAV), wrap=False, gap=None)
        for col, (key, icon, label) in zip(cols, PRIMARY_NAV):
            is_active = key == active or (key == "more" and active in SECONDARY)
            if col.button(t(label), icon=icon, key=f"nav_{key}", width="stretch",
                          type="primary" if is_active else "secondary"):
                if st.session_state.page != key:
                    st.session_state.page = key
                    st.rerun()


if __name__ == "__main__":
    main()
