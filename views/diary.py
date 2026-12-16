"""Food diary: meals by section, search/add, favorites, recents, manual entry."""
from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from core import database as db
from core import nutrition as N
from core import components as C
from core import state as S
from core import i18n
from core.i18n import t, loc

# Where a food can be added from (stored in session state as the English key).
SOURCES = ["Search", "Favorites", "Recent", "Saved meals", "Custom"]


def render(p: dict) -> None:
    ss = st.session_state
    ss.setdefault("diary_date", date.today().isoformat())
    C.ramadan_banner()   # #11

    # ---- date navigator ----
    cur = date.fromisoformat(ss.diary_date)
    is_today = cur == date.today()
    d = ss.diary_date
    totals = db.day_totals(d)
    prof = db.get_profile() or {}
    goal = prof.get("calorie_goal", 2000)

    nav1, nav2, nav3 = st.columns([1, 6, 1], wrap=False, vertical_alignment="center")
    if nav1.button(i18n.tf("Previous day", "আগের দিন"), key="ib_prev", icon=":material/chevron_left:"):
        ss.diary_date = (cur - timedelta(days=1)).isoformat()
        st.rerun()
    title = t("Today") if is_today else (
        t("Yesterday") if cur == date.today() - timedelta(days=1) else _date_label(cur))
    left = goal - totals["calories"]
    left_txt = (i18n.tf(f"{C.fmt(left)} kcal left of {C.fmt(goal)}", f"{C.fmt(goal)}-এর মধ্যে {C.fmt(left)} ক্যালরি বাকি")
                if left >= 0 else
                i18n.tf(f"{C.fmt(-left)} kcal over {C.fmt(goal)}", f"{C.fmt(goal)}-এর চেয়ে {C.fmt(-left)} ক্যালরি বেশি"))
    nav2.markdown(f"<div style='text-align:center'><div class='ns-title' style='font-size:1.375rem;margin:0'>"
                  f"{title}</div><div class='ns-sub'>{left_txt}</div></div>", unsafe_allow_html=True)
    if nav3.button(i18n.tf("Next day", "পরের দিন"), key="ib_next", icon=":material/chevron_right:",
                   disabled=is_today):
        ss.diary_date = (cur + timedelta(days=1)).isoformat()
        st.rerun()
    frac = min(1.0, totals["calories"] / goal) if goal else 0
    C.html(C.progress(frac, "var(--warn)" if left < 0 else "var(--leaf)"))

    # ---- empty state (#5) when the whole day is blank ----
    if totals["items"] == 0:
        C.empty("restaurant", i18n.tf("Nothing logged for this day", "এই দিনে কিছু লেখা হয়নি"),
                i18n.tf("Search the food list, scan a photo, or create your own food below.",
                        "নিচে খাবারের তালিকায় খুঁজুন, ছবি স্ক্যান করুন বা নিজের খাবার তৈরি করুন।"))

    # ---- add food panel ----
    # Opens by itself the first time a day is empty, or when Today's "Add food" sent
    # you here; after that it stays the way you left it (it no longer snaps shut
    # after each food you add).
    if ss.pop("diary_open_add", False) or ("diary_add_panel" not in ss and totals["items"] == 0):
        ss["diary_add_panel"] = True
    panel = st.expander(t("Add food"), key="diary_add_panel", on_change="rerun", icon=":material/add_circle:")
    with panel:
        if panel.open:
            _add_panel(d)

    # ---- meals ----
    meal_list = S.meals()
    by_meal: dict[str, list] = {m: [] for m, _ in meal_list}
    for f in db.get_foods(d):
        by_meal.setdefault(f["meal"], []).append(f)
    # include any logged meals not in the current set (so toggling Ramadan mode
    # never hides previously-logged data)
    extra = [(m, "") for m in by_meal if m not in dict(meal_list) and by_meal[m]]

    for meal, _ in meal_list + extra:
        items = by_meal.get(meal, [])
        cals = sum(i["calories"] * i["qty"] for i in items)
        with C.card(f"meal_{meal}"):
            C.html(f"<div class='ns-meal-head'><b>{t(meal)}</b>"
                   f"<span>{loc(f'{int(cals)} kcal') if items else ''}</span></div>")
            if not items:
                C.html(f"<div class='ns-sub ns-faint'>{t('Nothing logged yet.')}</div>")
            for it in items:
                qty = it["qty"] or 1
                with st.container(key=f"row_{it['id']}"):
                    info, dec, num, inc, dele = st.columns([6.2, 1, 0.8, 1, 1], wrap=False,
                                                           vertical_alignment="center", gap=None)
                    info.markdown(C.food_row(it, qty, size=40), unsafe_allow_html=True)
                    if dec.button(i18n.tf("Decrease quantity", "পরিমাণ কমান"), key=f"ib_dec{it['id']}",
                                  icon=":material/remove:"):
                        db.adjust_food_qty(it["id"], -1)
                        st.rerun()
                    num.markdown(f"<div class='ns-qty ns-n'>{loc(f'{qty:g}')}</div>", unsafe_allow_html=True)
                    if inc.button(i18n.tf("Increase quantity", "পরিমাণ বাড়ান"), key=f"ib_inc{it['id']}",
                                  icon=":material/add:"):
                        db.adjust_food_qty(it["id"], +1)
                        st.rerun()
                    if dele.button(i18n.tf("Remove", "মুছুন"), key=f"ib_del{it['id']}",
                                   icon=":material/close:"):
                        db.delete_food(it["id"])
                        st.rerun()

    S.run_achievement_check()


_BN_DAYS = ["সোম", "মঙ্গল", "বুধ", "বৃহস্পতি", "শুক্র", "শনি", "রবি"]
_BN_MONTHS = ["জানু", "ফেব্রু", "মার্চ", "এপ্রিল", "মে", "জুন", "জুলাই", "আগস্ট", "সেপ্টে", "অক্টো", "নভে", "ডিসে"]


def _date_label(d: date) -> str:
    return i18n.tf(d.strftime("%a, %d %b"), f"{_BN_DAYS[d.weekday()]}, {d.day} {_BN_MONTHS[d.month - 1]}")


def _add_panel(log_date: str):
    ss = st.session_state
    open_food = _build_food_dialog(log_date)   # #2 food-detail dialog
    if "pending_src" in ss:                      # queued by "Create … as your own food"
        ss["add_src"] = ss.pop("pending_src")
    if ss.get("add_src") not in SOURCES:
        ss["add_src"] = "Search"
    src = st.segmented_control(i18n.tf("Add from", "কোথা থেকে যোগ করবেন"), SOURCES, key="add_src",
                               format_func=t, label_visibility="collapsed", required=True, wrap=False)
    meals = [m for m, _ in S.meals()]
    if ss.get("add_meal") not in meals:
        ss["add_meal"] = meals[S.meal_index_now()] if log_date == db.today() else meals[0]
    meal = st.selectbox(t("Meal"), meals, key="add_meal", format_func=t)

    if src == "Search":
        # apply a recent-search chip queued on the previous run (set BEFORE the widget)
        if "pending_search" in ss:
            ss["add_q"] = ss.pop("pending_search")
        q = st.text_input(t("Search foods"), key="add_q", live=True, type="search",
                          icon=":material/search:", label_visibility="collapsed",
                          placeholder=i18n.tf("Search: biryani, mango, burger, ilish",
                                              "খুঁজুন: বিরিয়ানি, আম, বার্গার, ইলিশ")) or ""
        cat = st.pills(t("Cuisine"), N.categories(), default=None, key="add_cat",
                       label_visibility="collapsed", format_func=t, wrap=False) or "All"
        # recent searches (#9) — quick chips when the box is empty
        if not q.strip():
            recents = db.get_recent_searches()
            if recents:
                C.html(f"<div class='ns-sub' style='margin-bottom:-8px'>"
                       f"{i18n.tf('Recent searches', 'সাম্প্রতিক খোঁজা')}</div>")
                with st.container(horizontal=True, wrap=False, key="chips_recent", gap="small"):
                    for i, term in enumerate(recents[:6]):
                        if st.button(term, key=f"rs{i}", icon=":material/history:"):
                            ss["pending_search"] = term
                            st.rerun()
        # show more when browsing a whole cuisine without a query
        limit = 14 if q.strip() else (40 if cat != "All" else 14)
        results = N.search_foods(q, limit=limit, category=cat)
        if not results and q.strip():
            st.caption(i18n.tf(f"No foods match “{q}”.", f"“{q}” নামে কোনো খাবার পাওয়া যায়নি।"))
            if st.button(i18n.tf(f"Create “{q}” as your own food", f"“{q}” নিজের খাবার হিসেবে তৈরি করুন"),
                         width="stretch", key="create_from_search", icon=":material/edit:"):
                ss["prefill_name"] = q
                ss["pending_src"] = "Custom"   # the source picker already exists in this run
                st.rerun()
        for i, f in enumerate(results):
            _food_button(f, meal, log_date, f"srch{i}", open_food=open_food, query=q)

    elif src == "Favorites":
        favs = db.favorites()
        if not favs:
            st.caption(t("Your most-logged foods will appear here."))
        for i, f in enumerate(favs):
            n = f["freq"]
            _food_button(f, meal, log_date, f"fav{i}", open_food=open_food,
                         subtitle=i18n.tf(f"logged {n} {'time' if n == 1 else 'times'}", f"{n} বার লেখা"))

    elif src == "Recent":
        recents = db.recent_foods()
        if not recents:
            st.caption(t("Recently logged foods will appear here."))
        for i, f in enumerate(recents):
            _food_button(f, meal, log_date, f"rec{i}", open_food=open_food)

    elif src == "Saved meals":
        _meal_templates_panel(meal, log_date)

    else:  # Custom — create your own food
        st.caption(t("Add a food that isn't in the list. You can attach a photo and keep it in "
                     "My foods to use again."))
        with st.form("manual_food", clear_on_submit=True):
            name = st.text_input(t("Food name"), value=ss.pop("prefill_name", ""),
                                 placeholder=i18n.tf("e.g. Grandma's beef tehari",
                                                     "যেমন দাদির গরুর তেহারি"))
            c1, c2, c3 = st.columns([1, 2.2, 1.3], wrap=False)
            emoji = c1.text_input(t("Emoji"), value="🍽️", max_chars=2)
            unit = c2.text_input(t("Serving"), value="1 serving",
                                 placeholder=i18n.tf("e.g. 1 plate, 250 g", "যেমন ১ প্লেট, ২৫০ গ্রাম"))
            qty = c3.number_input(t("Qty"), 0.25, 20.0, 1.0, 0.25, format="%g")
            photo = st.file_uploader(t("Photo (optional)"), type=["jpg", "jpeg", "png", "webp"])
            st.caption(t("Per serving. Macros in grams."))
            with st.container(key="nostep_manual"):
                m1, m2, m3, m4, m5 = st.columns(5, wrap=False, gap="small")
                cal = m1.number_input(t("kcal"), 0, 4000, 250)
                pro = m2.number_input(t("Protein"), 0, 400, 10)
                car = m3.number_input(t("Carbs"), 0, 600, 30)
                fat = m4.number_input(t("Fat"), 0, 300, 8)
                fib = m5.number_input(t("Fiber"), 0, 150, 3)
            save_lib = st.checkbox(t("Keep in My foods to use again"), value=True)
            if st.form_submit_button(t("Add to diary"), type="primary", width="stretch"):
                image = C.image_to_datauri(photo) if photo else ""
                item = {"name": name or "Custom food", "emoji": emoji or "🍽️", "image": image,
                        "unit": unit or "1 serving", "calories": cal, "protein": pro,
                        "carbs": car, "fat": fat, "fiber": fib}
                if save_lib:
                    db.add_custom_food(item)
                db.add_food(meal, {**item, "qty": qty, "source": "custom"}, log_date)
                S.run_achievement_check()
                shown = name or i18n.tf("food", "খাবার")
                st.toast(i18n.tf(f"Added {shown} to {t(meal)}", f"{shown} {t(meal)}-এ যোগ হয়েছে")
                         + (i18n.tf(" and kept in My foods", ", আমার খাবার-এ রাখা হয়েছে") if save_lib else ""),
                         icon=":material/check_circle:")
                st.rerun()


def _food_button(f: dict, meal: str, log_date: str, key: str, subtitle: str = "",
                 open_food=None, query: str = ""):
    cat = f.get("cat")
    extra = subtitle or (t(cat) if cat and cat not in ("Everyday", None) else "")
    with st.container(key=f"row_{key}"):
        c1, c2, c3 = st.columns([6, 1, 1.8], wrap=False, vertical_alignment="center", gap="small")
        c1.markdown(C.food_row(f, 1, size=44, extra=extra, macros=False), unsafe_allow_html=True)
        # the info button opens the detail sheet (#2) with portion presets (#10)
        if open_food and c2.button(i18n.tf("Details and portion", "বিবরণ ও পরিমাণ"), key=f"ib_{key}_i",
                                   icon=":material/tune:"):
            if query:
                db.add_recent_search(query)
            st.session_state["detail_qty"] = 1.0
            open_food(f, meal)
        if c3.button(t("Add"), key=key, width="stretch"):
            db.add_food(meal, {**f, "qty": 1, "unit": f.get("unit") or "1 serving",
                               "image": f.get("image", ""), "source": "library"}, log_date)
            if query:
                db.add_recent_search(query)
            S.run_achievement_check()
            st.toast(i18n.tf(f"Added {f['name']} to {t(meal)}", f"{t(f['name'])} {t(meal)}-এ যোগ হয়েছে"),
                     icon=":material/check_circle:")
            st.rerun()


# ----------------------- food detail sheet (#2) + presets (#10) --------------
def _build_food_dialog(log_date: str):
    """Return a localized @st.dialog showing a food's macros, portion presets and Add."""
    @st.dialog(i18n.tf("Food details", "খাবারের বিবরণ"))
    def _dlg(f: dict, meal: str):
        _food_detail_body(f, meal, log_date)
    return _dlg


def _food_detail_body(f: dict, meal: str, log_date: str) -> None:
    ss = st.session_state
    cals = f.get("calories", 0)
    C.html(f"<div class='ns-food'>{C.food_thumb(f, 64)}<div class='ns-food-main'>"
           f"<div class='ns-food-name' style='font-size:1.125rem'>{C.esc(t(f['name']))}</div>"
           f"<div class='ns-sub'>{C.esc(loc(f.get('unit') or '1 serving'))}</div></div></div>")
    C.stats([
        (t("Calories"), int(cals), "kcal"),
        (t("Protein"), int(f.get("protein", 0)), "g"),
        (t("Carbs"), int(f.get("carbs", 0)), "g"),
        (t("Fat"), int(f.get("fat", 0)), "g"),
    ])

    C.html(f"<div class='ns-sub' style='margin:4px 0 -6px'>{i18n.tf('Portion', 'পরিমাণ')}</div>")
    ss.setdefault("detail_qty", 1.0)
    pc = st.columns([1, 1, 1, 2.2], wrap=False, vertical_alignment="bottom")
    for i, (lbl, val) in enumerate([("½", 0.5), ("1", 1.0), ("2", 2.0)]):
        if pc[i].button(loc(lbl), key=f"pp_{i}", width="stretch",
                        type="primary" if abs(ss["detail_qty"] - val) < 1e-9 else "secondary"):
            ss["detail_qty"] = float(val)
            st.rerun(scope="fragment")   # redraw only the dialog; a full rerun would close it
    qty = pc[3].number_input(i18n.tf("Quantity", "পরিমাণ"), 0.25, 30.0, step=0.25, format="%g",
                             key="detail_qty", label_visibility="collapsed")

    total = int(cals * qty)
    label = i18n.tf(f"Add {C.fmt(total)} kcal to {t(meal)}", f"{t(meal)}-এ {C.fmt(total)} ক্যালরি যোগ করুন")
    if st.button(label, type="primary", width="stretch", key="detail_add"):
        db.add_food(meal, {**f, "qty": float(qty), "unit": f.get("unit") or "1 serving",
                           "image": f.get("image", ""), "source": "library"}, log_date)
        S.run_achievement_check()
        ss.pop("detail_qty", None)
        st.toast(i18n.tf(f"Added {f['name']} to {t(meal)}",
                         f"{t(f['name'])} {t(meal)}-এ যোগ হয়েছে"), icon=":material/check_circle:")
        st.rerun()


# --------------------------- meal templates (#1) -----------------------------
def _meal_templates_panel(meal: str, log_date: str) -> None:
    tpls = db.get_meal_templates()
    if not tpls:
        st.caption(i18n.tf("Save a meal you eat often, then add the whole thing in one tap.",
                           "প্রায়ই খান এমন খাবার সেট সেভ করুন, পরে এক ট্যাপে পুরোটা যোগ করুন।"))
    for i, tpl in enumerate(tpls):
        items = tpl.get("items", [])
        tot = int(sum(it.get("calories", 0) * it.get("qty", 1) for it in items))
        n = len(items)
        meta = i18n.tf(f"{n} {'item' if n == 1 else 'items'}, {tot} kcal", f"{n}টি খাবার, {tot} ক্যালরি")
        names = ", ".join(t(it.get("name", "")) for it in items[:4])
        with st.container(key=f"row_tpl{i}"):
            c1, c2, c3 = st.columns([6, 1.8, 1], wrap=False, vertical_alignment="center", gap="small")
            c1.markdown(f"<div class='ns-food-main'><div class='ns-food-name'>{C.esc(tpl['name'])}</div>"
                        f"<div class='ns-food-meta'><span class='kc'>{loc(meta)}</span></div>"
                        f"<div class='ns-sub ns-faint' style='font-size:.8125rem'>{C.esc(names)}</div></div>",
                        unsafe_allow_html=True)
            if c2.button(t("Add"), key=f"tpl{i}", width="stretch"):
                for it in items:
                    db.add_food(meal, {**it, "qty": it.get("qty", 1), "source": "template"}, log_date)
                S.run_achievement_check()
                st.toast(i18n.tf(f"Added “{tpl['name']}” to {t(meal)}",
                                 f"“{tpl['name']}” {t(meal)}-এ যোগ হয়েছে"), icon=":material/check_circle:")
                st.rerun()
            if c3.button(i18n.tf("Delete saved meal", "সেভ করা খাবার মুছুন"), key=f"ib_deltpl{i}",
                         icon=":material/delete:"):
                db.delete_meal_template(tpl["name"])
                st.rerun()

    cur = [f for f in db.get_foods(log_date) if f["meal"] == meal]
    if cur:
        with st.form("save_tpl", clear_on_submit=True):
            nm = st.text_input(i18n.tf("Name for this meal", "এই খাবার সেটের নাম"),
                               placeholder=i18n.tf(f"e.g. My {t(meal)}", f"যেমন আমার {t(meal)}"))
            n = len(cur)
            if st.form_submit_button(
                    i18n.tf(f"Save this {t(meal)} ({n} {'item' if n == 1 else 'items'})",
                            f"এই {t(meal)} সেভ করুন ({n}টি)"),
                    type="primary", width="stretch"):
                keys = ("name", "emoji", "image", "unit", "calories", "protein",
                        "carbs", "fat", "fiber", "qty")
                items = [{k: it.get(k) for k in keys} for it in cur]
                db.save_meal_template(nm or t(meal), items)
                st.toast(i18n.tf("Meal saved", "খাবার সেট সেভ হয়েছে"), icon=":material/check_circle:")
                st.rerun()
    else:
        st.caption(i18n.tf(f"Add foods to {t(meal)} first, then save them here as one meal.",
                           f"আগে {t(meal)}-এ খাবার যোগ করুন, তারপর এখানে একটি সেট হিসেবে সেভ করুন।"))
