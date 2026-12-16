"""Food photo scan: capture/upload a photo, analyze it, edit, save to the diary."""
from __future__ import annotations

import streamlit as st

from core import ai
from core import database as db
from core import components as C
from core import state as S
from core import i18n
from core.i18n import t, loc


def render(p: dict) -> None:
    C.page_header("Scan a meal", "Take or upload a photo of your plate, check what it finds, then save it to your diary.")

    if ai.is_live():
        status = C.pill(i18n.tf(f"Recognition by {ai.get_config()['vision_model']}",
                                f"{ai.get_config()['vision_model']} দিয়ে শনাক্তকরণ"), "good", "check_circle")
    else:
        status = (C.pill(t("Offline estimate"), "", "cloud_off")
                  + "<div class='ns-sub' style='margin-top:6px'>"
                  + t("Without an AI key the app guesses from the photo's colours. "
                      "Add an Ollama key in Settings to recognise the actual foods.") + "</div>")
    C.html(f"<div>{status}</div>")

    tab_cam, tab_up = st.tabs([t("Camera"), t("Upload")])
    image_bytes = None
    with tab_cam:
        shot = st.camera_input(i18n.tf("Take a photo of your meal", "আপনার খাবারের ছবি তুলুন"),
                               label_visibility="collapsed")
        if shot:
            image_bytes = shot.getvalue()
    with tab_up:
        up = st.file_uploader(i18n.tf("Upload a food photo", "খাবারের ছবি আপলোড করুন"),
                              type=["jpg", "jpeg", "png", "webp"],
                              accept_multiple_files=False, label_visibility="collapsed")
        if up:
            image_bytes = up.getvalue()

    # New image -> reset previous analysis
    if image_bytes and st.session_state.get("scan_hash") != hash(image_bytes):
        st.session_state.scan_hash = hash(image_bytes)
        st.session_state.scan_result = None
        st.session_state.scan_bytes = image_bytes

    if st.session_state.get("scan_bytes"):
        st.image(st.session_state.scan_bytes, width="stretch")

        if st.session_state.get("scan_result") is None:
            if st.button(t("Analyze photo"), type="primary", width="stretch",
                         icon=":material/center_focus_strong:", key="scan_analyze"):
                _run_analysis(st.session_state.scan_bytes)
                st.rerun()
        else:
            _show_results(p)


def _run_analysis(image_bytes: bytes) -> None:
    with st.spinner(i18n.tf("Looking at your photo…", "ছবিটি দেখা হচ্ছে…")):
        result = ai.analyze_food(image_bytes)
    st.session_state.scan_result = result
    st.session_state.has_scanned = True


def _show_results(p: dict) -> None:
    res = st.session_state.scan_result
    foods = res["foods"]
    C.note(C.esc(_note_text(res)), "good" if res["live"] else "")

    if not foods:
        st.warning(t("No foods found. Try a closer, brighter photo."))
        return

    C.section("Found in your photo", "Adjust any number before saving. Macros are in grams.")
    meals = [m for m, _ in S.meals()]
    meal = st.selectbox(t("Add to meal"), meals, index=S.meal_index_now(), format_func=t)

    edited = []
    for i, f in enumerate(foods):
        conf = int(f.get("confidence", 0.75) * 100)
        tone = "good" if conf >= 80 else ("" if conf >= 65 else "warn")
        with st.container(key=f"ns_card_nostep_scan_{i}"):
            C.html(
                f"<div class='ns-food'>{C.food_thumb(f, 40)}<div class='ns-food-main'>"
                f"<div class='ns-food-name'>{C.esc(t(f['name']))}</div>"
                f"<div class='ns-food-meta'><span>{C.esc(loc(f.get('unit', '1 serving')))}</span></div></div>"
                f"{C.pill(i18n.tf(f'{conf}% sure', f'{conf}% নিশ্চিত'), tone)}</div>"
            )
            c1, c2, c3, c4, c5 = st.columns(5, wrap=False, gap="small")
            cal = c1.number_input(t("kcal"), 0, 3000, int(f["calories"]), key=f"cal{i}")
            pro = c2.number_input(t("Protein"), 0, 300, int(f["protein"]), key=f"pro{i}")
            car = c3.number_input(t("Carbs"), 0, 400, int(f["carbs"]), key=f"car{i}")
            fat = c4.number_input(t("Fat"), 0, 200, int(f["fat"]), key=f"fat{i}")
            fib = c5.number_input(t("Fiber"), 0, 100, int(f["fiber"]), key=f"fib{i}")
            keep = st.checkbox(t("Include"), value=True, key=f"keep{i}")
        if keep:
            edited.append({**f, "calories": cal, "protein": pro, "carbs": car,
                           "fat": fat, "fiber": fib})

    total = sum(e["calories"] for e in edited)
    n = len(edited)
    items_lbl = i18n.tf(f"{n} {'item' if n == 1 else 'items'} to {meal}", f"{n}টি খাবার, {t(meal)}-এ")
    C.html(f"<div class='ns-surface' style='display:flex;justify-content:space-between;align-items:flex-end'>"
           f"<div><div class='ns-sub'>{t('Total')}</div>"
           f"<div class='ns-n' style='font-size:2.5rem;line-height:1;font-weight:600'>{C.fmt(total)}"
           f"<span class='ns-sub' style='font-variation-settings:normal;margin-left:4px'>{t('kcal')}</span></div></div>"
           f"<div class='ns-sub'>{items_lbl}</div></div>")

    b1, b2 = st.columns([1, 2], wrap=False)
    if b1.button(t("Discard"), width="stretch", key="scan_discard"):
        _clear()
        st.rerun()
    if b2.button(t("Save to diary"), type="primary", width="stretch", disabled=not edited,
                 key="scan_save"):
        for e in edited:
            db.add_food(meal, {**e, "source": e.get("source", "ai_vision")})
        S.run_achievement_check()
        _clear()
        st.toast(i18n.tf(f"Added {n} {'item' if n == 1 else 'items'} to {meal}",
                         f"{n}টি খাবার {t(meal)}-এ যোগ হয়েছে"), icon=":material/check_circle:")
        st.session_state["diary_date"] = db.today()
        S.go("diary")


def _note_text(res: dict) -> str:
    """The analysis note in the active language (the AI layer writes it in English)."""
    kind = res.get("kind")
    model = res.get("model", "")
    if kind == "live":
        return i18n.tf(f"Recognised by {model}.", f"{model} দিয়ে শনাক্ত করা হয়েছে।")
    if kind == "live_empty":
        return i18n.tf(f"{model} found no food in this photo.", f"{model} এই ছবিতে কোনো খাবার পায়নি।")
    if kind == "fallback":
        return i18n.tf(f"The AI model couldn't be reached ({res.get('error', '')}), so this is an estimate "
                       "from the photo's colours.",
                       f"এআই মডেলে পৌঁছানো যায়নি ({res.get('error', '')}), তাই এটি ছবির রং থেকে আনুমানিক হিসাব।")
    if kind == "offline":
        return i18n.tf("Estimate from the photo's colours. Check the names and numbers before saving.",
                       "ছবির রং থেকে আনুমানিক হিসাব। সেভ করার আগে নাম ও সংখ্যাগুলো দেখে নিন।")
    return res.get("note", "")


def _clear():
    for k in ("scan_bytes", "scan_result", "scan_hash"):
        st.session_state.pop(k, None)
