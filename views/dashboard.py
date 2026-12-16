"""Today: the plate (calories left), macros, quick add, water, weight and habits."""
from __future__ import annotations

import datetime as dt

import streamlit as st

from core import database as db
from core import components as C
from core import gamification as gm
from core import state as S
from core import i18n
from core.i18n import t, loc


def render(p: dict) -> None:
    ctx = S.daily_context()
    prof = ctx["profile"]
    name = C.esc(prof.get("name") or "")

    # ---- date + greeting ----
    today = dt.date.today()
    date_line = i18n.tf(today.strftime("%A, %d %B"), _date_bn(today))
    greet = t(_greeting())
    C.html(f"<div class='ns-head'><div class='ns-date'>{date_line}</div>"
           f"<div class='ns-title'>{greet}{', ' + name if name else ''}</div></div>")

    C.ramadan_banner()

    chips = _insights(ctx)
    if chips:
        C.html("<div class='ns-pills'>" + "".join(C.pill(txt, tone, "check" if tone == "good" else "")
                                                  for tone, _, txt in chips) + "</div>")

    # ---- the plate ----
    by_meal = db.meal_totals()
    order = [m for m, _ in S.meals()]
    meals = [(m, by_meal.get(m, 0)) for m in order]
    meals += [(m, k) for m, k in by_meal.items() if m not in order and k > 0]
    with C.card("plate"):
        C.plate(ctx["consumed"], ctx["calorie_goal"], meals)

    a1, a2 = st.columns(2, wrap=False)
    if a1.button(t("Scan a meal"), icon=":material/photo_camera:", width="stretch",
                 type="primary", key="dash_scan"):
        S.go("scan")
    if a2.button(t("Add food"), icon=":material/add:", width="stretch", key="dash_add"):
        st.session_state["diary_open_add"] = True
        st.session_state["diary_date"] = db.today()
        S.go("diary")

    # ---- quick add: re-log a frequent food to the current meal ----
    favs = db.favorites(limit=8)
    if favs:
        meal_now = S.meal_now()
        C.html(f"<div class='ns-sub' style='margin:6px 0 -6px'>"
               f"{i18n.tf(f'Quick add to {t(meal_now)}', f'{t(meal_now)}-এ দ্রুত যোগ করুন')}</div>")
        with st.container(horizontal=True, wrap=False, key="chips_quick", gap="small"):
            for i, f in enumerate(favs):
                if st.button(t(f["name"]), key=f"qa{i}", icon=":material/add:"):
                    db.add_food(meal_now, {**f, "qty": 1, "unit": f.get("unit") or "1 serving",
                                           "source": "quickadd"})
                    S.run_achievement_check()
                    st.toast(i18n.tf(f"Added {f['name']} to {t(meal_now)}",
                                     f"{t(f['name'])} {t(meal_now)}-এ যোগ হয়েছে"),
                             icon=":material/check_circle:")
                    st.rerun()

    # ---- macros ----
    with C.card("macros"):
        C.card_title("Macros")
        C.macro_bars(ctx, {"protein_g": ctx["protein_goal"], "carbs_g": ctx["carbs_goal"],
                           "fat_g": ctx["fat_goal"], "fiber_g": 30})

    _food_breakdown(ctx)

    # ---- water + weight ----
    w1, w2 = st.columns(2, wrap=False)
    with w1:
        with C.card("water"):
            _water_tile(ctx)
    with w2:
        with C.card("weight"):
            _weight_tile(ctx, prof)

    # ---- habits ----
    _habits(ctx["streak"], gm.level_for(gm.total_xp()))

    # ---- shareable daily summary ----
    if ctx["items"] > 0:
        try:
            recap = C.daily_recap_image(ctx)
            st.download_button(
                i18n.tf("Share today's summary", "আজকের সারসংক্ষেপ শেয়ার করুন"),
                data=recap, file_name=f"macrolens-ai-{db.today()}.png", icon=":material/ios_share:",
                mime="image/png", width="stretch", key="dl_recap")
        except Exception:
            pass

    S.run_achievement_check()


def _habits(streak: int, lvl: dict) -> None:
    level_no = lvl["level"]
    C.html(
        "<div class='ns-habits'>"
        f"<div><span class='v ns-n'>{loc(str(streak))}{C.ico('local_fire_department')}</span>"
        f"<span class='k'>{i18n.tf('day streak', 'দিনের স্ট্রিক')}</span></div>"
        f"<div><span class='v ns-n'>{loc(str(gm.consistency_score()))}%</span>"
        f"<span class='k'>{i18n.tf('days logged, last 14', 'দিন লেখা, শেষ ১৪ দিনে')}</span></div>"
        f"<div><span class='v'>{t(lvl['name'])}</span>"
        f"<span class='k'>{i18n.tf(f'Level {level_no}', f'লেভেল {level_no}')}</span></div>"
        "</div>"
    )
    if lvl["is_max"]:
        txt = i18n.tf("Top level reached", "সর্বোচ্চ লেভেলে পৌঁছেছেন")
    else:
        to_go = lvl["next_at"] - lvl["xp"]
        txt = i18n.tf(f"{to_go} XP to level {level_no + 1}", f"লেভেল {level_no + 1}-এ যেতে আরও {to_go} XP")
    C.html(f"<div style='margin-top:-4px'>{C.progress(lvl['progress'] / 100, 'var(--turmeric)')}"
           f"<div class='ns-sub' style='margin-top:6px'>{txt}</div></div>")


def _water_tile(ctx: dict) -> None:
    have, goal = ctx["water"], ctx["water_goal"]
    C.html(
        "<div style='display:flex;gap:12px;align-items:flex-end'>"
        f"<div class='ns-glass'>{C.glass(have, goal, width=44, uid='dash')}</div>"
        f"<div style='min-width:0'><div class='ns-sub'>{t('Water')}</div>"
        f"<div class='ns-n' style='font-size:2rem;line-height:1;font-weight:600'>{C.fmt(have)}</div>"
        f"<div class='ns-sub'>{i18n.tf(f'of {C.fmt(goal)} ml', f'{C.fmt(goal)} মিলির মধ্যে')}</div></div></div>"
    )
    if st.button(i18n.tf("+250 ml", "+২৫০ মিলি"), width="stretch", key="dash_water"):
        db.add_water(250)
        S.run_achievement_check()
        st.rerun()


def _weight_tile(ctx: dict, prof: dict) -> None:
    weights = db.get_weights()
    target = prof.get("target_weight_kg")
    if weights:
        cur, start = weights[-1]["weight_kg"], weights[0]["weight_kg"]
    else:
        cur = start = prof.get("weight_kg")
    if cur is None:
        C.html(f"<div class='ns-sub'>{t('Weight')}</div>"
               f"<div class='ns-sub' style='margin:14px 0 18px'>{t('No weight logged yet')}</div>")
    else:
        delta = cur - (start if start is not None else cur)
        good = (delta < 0 and ctx["goal"] == "Lose weight") or \
               (delta > 0 and ctx["goal"] in ("Gain weight", "Build muscle"))
        tone = "var(--leaf)" if good else "var(--ink-2)"
        if abs(delta) >= 0.05:
            sign = "−" if delta < 0 else "+"
            change = i18n.tf(f"{sign}{abs(delta):.1f} kg since start", f"শুরু থেকে {sign}{abs(delta):.1f} কেজি")
        else:
            change = i18n.tf("No change yet", "এখনও পরিবর্তন নেই")
        bar = ""
        if target is not None and start is not None and abs(start - target) > 0.05:
            frac = max(0.0, min(1.0, (start - cur) / (start - target)))
            bar = f"<div style='margin-top:8px'>{C.progress(frac)}</div>"
            if abs(cur - target) < 0.3:
                change = i18n.tf("Target reached", "লক্ষ্যে পৌঁছেছেন")
                tone = "var(--leaf)"
        C.html(
            f"<div class='ns-sub'>{t('Weight')}</div>"
            f"<div class='ns-n' style='font-size:2rem;line-height:1;font-weight:600;margin-top:2px'>"
            f"{loc(f'{cur:g}')}<span class='ns-sub' style='font-variation-settings:normal;margin-left:3px'>"
            f"{i18n.tf('kg', 'কেজি')}</span></div>"
            f"<div class='ns-sub' style='color:{tone}'>{change}</div>{bar}"
        )
    if st.button(t("Log weight"), width="stretch", key="dash_weight"):
        S.go("weight")


def _food_breakdown(ctx: dict) -> None:
    """Expandable list of today's foods, grouped by meal."""
    foods = db.get_foods()
    label = i18n.tf(f"What you ate today ({ctx['items']})", f"আজ যা খেয়েছেন ({ctx['items']})")
    with st.expander(label):
        if not foods:
            st.caption(t("Nothing logged yet today. Scan or add a meal to see it here."))
            return
        by_meal: dict[str, list] = {}
        for f in foods:
            by_meal.setdefault(f["meal"], []).append(f)
        order = [m for m, _ in S.meals()]
        order += [m for m in by_meal if m not in order]
        out = ""
        for meal in order:
            items = by_meal.get(meal)
            if not items:
                continue
            kcal = sum(i["calories"] * i["qty"] for i in items)
            out += (f"<div class='ns-meal-head' style='margin-top:10px'><b>{t(meal)}</b>"
                    f"<span>{loc(f'{int(kcal)} kcal')}</span></div><div class='ns-rows'>"
                    + "".join(C.food_row(it, it["qty"] or 1, size=36) for it in items) + "</div>")
        C.html(out)
        if st.button(t("Open the diary"), key="macro_to_diary", type="tertiary", icon=":material/menu_book:"):
            S.go("diary")


def _greeting() -> str:
    h = dt.datetime.now().hour
    if h < 12:
        return "Good morning"
    if h < 18:
        return "Good afternoon"
    return "Good evening"


_BN_DAYS = ["সোমবার", "মঙ্গলবার", "বুধবার", "বৃহস্পতিবার", "শুক্রবার", "শনিবার", "রবিবার"]
_BN_MONTHS = ["জানুয়ারি", "ফেব্রুয়ারি", "মার্চ", "এপ্রিল", "মে", "জুন", "জুলাই", "আগস্ট",
              "সেপ্টেম্বর", "অক্টোবর", "নভেম্বর", "ডিসেম্বর"]


def _date_bn(d: dt.date) -> str:
    return f"{_BN_DAYS[d.weekday()]}, {d.day} {_BN_MONTHS[d.month - 1]}"


def _insights(ctx: dict) -> list[tuple[str, str, str]]:
    """Short status lines built from today's numbers: (tone, icon, text)."""
    out: list[tuple[str, str, str]] = []
    rem = int(ctx["remaining"])
    if ctx["consumed"] > 0 and 0 <= rem <= 200:
        out.append(("good", "check", i18n.tf("On target", "লক্ষ্যের মধ্যে")))
    p_left = int(max(0, ctx["protein_goal"] - ctx["protein"]))
    if ctx["protein"] > 0 and ctx["protein"] >= ctx["protein_goal"]:
        out.append(("good", "check", i18n.tf("Protein goal reached", "প্রোটিনের লক্ষ্য পূরণ")))
    elif p_left > 0 and ctx["consumed"] > 0:
        out.append(("", "egg", i18n.tf(f"{p_left} g protein to go", f"আরও {p_left} গ্রাম প্রোটিন")))
    w_left = int(max(0, ctx["water_goal"] - ctx["water"]))
    if ctx["water"] > 0 and ctx["water"] >= ctx["water_goal"]:
        out.append(("good", "water_drop", i18n.tf("Water goal reached", "পানির লক্ষ্য পূরণ")))
    elif w_left > 0:
        out.append(("", "water_drop", i18n.tf(f"{C.fmt(w_left)} ml water to go", f"আরও {C.fmt(w_left)} মিলি পানি")))
    return out[:3]
