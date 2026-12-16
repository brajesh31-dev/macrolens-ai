"""Nutrition coach: a conversation grounded in the user's live numbers."""
from __future__ import annotations

import streamlit as st

from core import ai
from core import database as db
from core import components as C
from core import state as S
from core import i18n
from core.i18n import t

SUGGESTIONS = [
    "What should I eat for dinner?",
    "How am I doing today?",
    "Give me a high-protein snack",
    "Am I drinking enough water?",
]


def render(p: dict) -> None:
    live = ai.is_live()
    status = (C.pill(t("Connected"), "good", "check_circle") if live
              else C.pill(t("Offline answers"), "", "cloud_off"))
    C.html(f"<div class='ns-head' style='display:flex;justify-content:space-between;align-items:flex-start;gap:12px'>"
           f"<div><div class='ns-title'>{t('Coach')}</div>"
           f"<div class='ns-lede'>{t('Advice based on what you have logged today.')}</div></div>"
           f"<div style='padding-top:8px;flex:none'>{status}</div></div>")
    if not live:
        C.note(i18n.tf("Answers come from your own numbers for calories, protein, water and weight. "
                       "Add an Ollama key in <b>Settings</b> to ask anything.",
                       "উত্তরগুলো আসে আপনার ক্যালরি, প্রোটিন, পানি ও ওজনের হিসাব থেকে। "
                       "যেকোনো প্রশ্ন করতে <b>সেটিংসে</b> একটি Ollama কী দিন।"))

    history = db.get_chat()
    if history:
        if st.button(i18n.tf("Clear conversation", "কথোপকথন মুছুন"), key="clear_chat",
                     type="tertiary", icon=":material/delete_sweep:"):
            db.clear_chat()
            st.rerun()

    for msg in history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # suggested questions until the conversation gets going
    if len(history) < 2:
        C.html(f"<div class='ns-sub' style='margin-top:4px'>{t('Try asking')}</div>")
        with st.container(horizontal=True, key="chips_suggest", gap="small"):
            for i, s in enumerate(SUGGESTIONS):
                if st.button(t(s), key=f"sug{i}"):
                    _send(t(s))   # send the localized text so the chat stays in one language
                    st.rerun()

    prompt = st.chat_input(t("Ask your coach…"))
    if prompt:
        _send(prompt)
        st.rerun()


def _send(text: str) -> None:
    db.add_chat("user", text)
    ctx = S.daily_context()
    with st.chat_message("user"):
        st.markdown(text)
    with st.chat_message("assistant"):
        with st.spinner(i18n.tf("Thinking…", "ভাবছে…")):
            reply = ai.coach_reply(text, ctx, db.get_chat())
    db.add_chat("assistant", reply)
