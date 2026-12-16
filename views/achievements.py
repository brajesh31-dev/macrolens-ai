"""Achievements, level, streaks and consistency — the gamification hub."""
from __future__ import annotations

from core import components as C
from core import gamification as gm
from core import i18n
from core.i18n import t, loc


def render(p: dict) -> None:
    C.page_header("Achievements", "Badges and levels for logging steadily.")

    xp = gm.total_xp()
    lvl = gm.level_for(xp)
    streak = gm.current_streak()
    best = gm.longest_streak()

    # ---- level ----
    if lvl["is_max"]:
        nxt = i18n.tf("Top level reached", "সর্বোচ্চ লেভেলে পৌঁছেছেন")
    else:
        to_go = lvl["next_at"] - xp
        nxt = i18n.tf(f"{to_go} XP to level {lvl['level'] + 1}", f"লেভেল {lvl['level'] + 1}-এ যেতে আরও {to_go} XP")
    C.html(
        "<div class='ns-surface'>"
        "<div style='display:flex;justify-content:space-between;align-items:flex-end;gap:12px'>"
        f"<div><div class='ns-sub'>{_level_label(lvl['level'])}</div>"
        f"<div class='ns-title' style='margin:0'>{t(lvl['name'])}</div></div>"
        f"<div style='text-align:right'><div class='ns-n' style='font-size:2rem;line-height:1;font-weight:600'>"
        f"{C.fmt(xp)}</div><div class='ns-sub'>XP</div></div></div>"
        f"<div style='margin-top:12px'>{C.progress(lvl['progress'] / 100, 'var(--turmeric)')}</div>"
        f"<div class='ns-sub' style='margin-top:6px'>{nxt}</div></div>"
    )

    C.stats([
        (t("Current streak"), streak, i18n.tf("days", "দিন")),
        (t("Best streak"), best, i18n.tf("days", "দিন")),
        (t("Consistency"), f"{gm.consistency_score()}%", ""),
        (i18n.tf("Badges", "ব্যাজ"), f"{sum(1 for b in gm.all_with_status() if b['unlocked'])}/{len(gm.ACHIEVEMENTS)}"),
    ])

    # ---- badge grid ----
    badges = gm.all_with_status()
    unlocked = sum(1 for b in badges if b["unlocked"])
    C.section("Badges", i18n.tf(f"{unlocked} of {len(badges)} earned", f"{len(badges)}টির মধ্যে {unlocked}টি পেয়েছেন"))
    cells = ""
    for b in badges:
        state = "" if b["unlocked"] else " locked"
        icon = b["icon"] if b["unlocked"] else "lock"
        cells += (f"<div class='ns-badge{state}'><span class='ns-medal'>{C.ico(icon)}</span>"
                  f"<b>{t(b['name'])}</b><small>{t(b['desc'])}</small></div>")
    C.html(f"<div class='ns-badges'>{cells}</div>")


def _level_label(n: int) -> str:
    return i18n.tf(f"Level {n}", f"লেভেল {loc(str(n))}")
