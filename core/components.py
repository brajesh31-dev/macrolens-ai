"""
Reusable UI building blocks: theme injection, the plate (today's calories),
the water glass, macro bars, figure grids, food rows, charts and the shareable
daily summary. Keeps the views declarative.
"""
from __future__ import annotations

import html as _html
import math
from contextlib import contextmanager

import streamlit as st
import plotly.graph_objects as go

from core import theme as T
from core import database as db


# ------------------------------- theme / chrome ------------------------------
def get_mode() -> str:
    return db.get_meta("theme", "light") or "light"


def inject_theme() -> dict:
    mode = get_mode()
    scale = db.get_meta("text_scale", 1.0) or 1.0
    st.markdown(T.inject_css(mode, scale), unsafe_allow_html=True)
    return T.palette(mode)


def html(s: str) -> None:
    st.markdown(s, unsafe_allow_html=True)


def esc(s) -> str:
    """Escape user-supplied text (food names, template names) before it goes into HTML."""
    return _html.escape(str(s), quote=True)


def ico(name: str, extra: str = "") -> str:
    """A Material Symbols glyph (the icon font Streamlit already loads)."""
    return f"<span class='ns-ico{(' ' + extra) if extra else ''}' aria-hidden='true'>{name}</span>"


def fmt(n) -> str:
    """Whole number with thousands separators, in the active language's digits."""
    from core import i18n
    return i18n.num(f"{int(round(n or 0)):,}")


def ramadan_banner() -> None:
    """Fasting note shown on Today and the diary while Ramadan mode is on."""
    from core import i18n
    if not db.get_meta("ramadan_mode", False):
        return
    html("<div class='ns-note warm' style='margin-bottom:4px'>"
         + i18n.tf("Ramadan mode is on. Meals are grouped as Sehri and Iftar. "
                   "Drink water between Iftar and Sehri.",
                   "রমজান মোড চালু আছে। খাবার সেহরি ও ইফতারে ভাগ করা হয়েছে। "
                   "ইফতার ও সেহরির মাঝে পানি পান করুন।")
         + "</div>")


def page_header(title: str, sub: str = "") -> None:
    """Screen title (and an optional one-line description) at the top of a page."""
    from core.i18n import t
    out = f"<div class='ns-head'><div class='ns-title'>{t(title)}</div>"
    if sub:
        out += f"<div class='ns-lede'>{t(sub)}</div>"
    html(out + "</div>")


def section(title: str, sub: str = "") -> None:
    from core.i18n import t
    out = f"<div class='ns-h2'>{t(title)}</div>"
    if sub:
        out += f"<div class='ns-sub'>{t(sub)}</div>"
    html(out)


@contextmanager
def card(key: str):
    """A surface for widgets (charts, forms, rows). Styled through its key."""
    with st.container(key=f"ns_card_{key}"):
        yield


def card_title(title: str, sub: str = "") -> None:
    from core.i18n import t
    s = f"<div class='ns-h2' style='margin-top:0'>{t(title)}</div>"
    if sub:
        s += f"<div class='ns-sub'>{t(sub)}</div>"
    html(s)


def note(text: str, tone: str = "") -> None:
    html(f"<div class='ns-note {tone}'>{text}</div>")


def empty(icon: str, title: str, body: str) -> None:
    html(f"<div class='ns-empty'>{ico(icon)}<b>{title}</b>{body}</div>")


def pill(text: str, tone: str = "", icon: str = "") -> str:
    return f"<span class='ns-pill {tone}'>{ico(icon) if icon else ''}{text}</span>"


def image_to_datauri(uploaded, max_px: int = 420) -> str:
    """Convert an uploaded image to a small JPEG data URI for local storage."""
    try:
        import io
        import base64
        from PIL import Image
        img = Image.open(uploaded).convert("RGB")
        img.thumbnail((max_px, max_px))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=80)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return ""


def _enlarge_url(url: str) -> str:
    """Bump a Wikimedia thumbnail to a larger size for the full-view link."""
    if "upload.wikimedia.org" in url:
        import re
        return re.sub(r"/\d+px-", "/800px-", url)
    return url  # data URIs / originals open as-is


def food_thumb(item: dict, size: int = 40) -> str:
    """The food's photo (tap to open it full size). Under the photo sits the
    food's own emoji, which shows if there is no photo or it can't load."""
    item = item if isinstance(item, dict) else {}
    img = (item.get("image") or "").strip()
    glyph = esc(item.get("emoji") or (item.get("name") or "?")[:1].upper())
    fs = int(size * 0.5)
    out = (f"<span class='ns-thumb' style='width:{size}px;height:{size}px;font-size:{fs}px'>"
           f"<span aria-hidden='true'>{glyph}</span>")
    if img:
        # a background image (not <img>) so a photo that can't load leaves the
        # glyph visible instead of a broken-image icon
        url = img.replace('"', "%22").replace("'", "%27")
        out += f"<span class='ph' style='background-image:url(\"{url}\")'></span>"
        if not img.startswith("data:"):
            out += (f"<a href='{esc(_enlarge_url(img))}' target='_blank' rel='noopener' "
                    f"aria-label='Open photo'></a>")
    return out + "</span>"


food_icon = food_thumb   # older name


def food_row(item: dict, qty: float = 1, size: int = 40, extra: str = "", macros: bool = True) -> str:
    """One food: photo, name, then calories, serving and macros on a quiet line."""
    from core.i18n import t, loc
    q = qty or 1
    kc = loc(f"{int(round(item.get('calories', 0) * q))} kcal")
    unit = esc(loc(item.get("unit") or "1 serving"))
    qty_txt = f" <span class='ns-faint'>×{loc(f'{q:g}')}</span>" if q != 1 else ""
    meta = f"<span class='kc'>{kc}</span><span>{unit}</span>"
    if extra:
        meta += f"<span>{extra}</span>"
    mac = ""
    if macros:
        mac = "<div class='ns-food-macros'>" + "".join(
            f"<span>{t(k)} <b>{loc(str(int(item.get(f, 0) * q)))}</b></span>"
            for k, f in (("P", "protein"), ("C", "carbs"), ("F", "fat"))) + "</div>"
    return (f"<div class='ns-food'>{food_thumb(item, size)}<div class='ns-food-main'>"
            f"<div class='ns-food-name'>{esc(t(item.get('name', 'Food')))}{qty_txt}</div>"
            f"<div class='ns-food-meta'>{meta}</div>{mac}</div></div>")


# ------------------------------- the plate -----------------------------------
def _pt(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg - 90)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def _arc(cx: float, cy: float, r: float, a0: float, a1: float) -> str:
    x0, y0 = _pt(cx, cy, r, a0)
    x1, y1 = _pt(cx, cy, r, a1)
    large = 1 if (a1 - a0) > 180 else 0
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}"


def plate(consumed: float, goal: int, meals: list[tuple[str, float]]) -> None:
    """Today's calories as a plate seen from above. The rim fills meal by meal
    (in the order of the day); the middle shows what is left."""
    from core import i18n
    from core.i18n import t
    consumed = max(0.0, float(consumed or 0))
    goal = int(goal or 0) or 1
    over = consumed > goal
    span = consumed if over else goal
    cx = cy = 120
    r = 100
    gap = 2.4
    segs, a = [], 0.0
    filled = [(n, k) for n, k in meals if k > 0]
    for i, (name, kcal) in enumerate(meals):
        if kcal <= 0:
            continue
        sweep = 360.0 * kcal / span
        g = gap if len(filled) > 1 else 0
        a0, a1 = a + g / 2, min(a + sweep - g / 2, a + 359.6)
        if a1 - a0 > 0.4:
            colour = f"var(--meal-{min(i, 3) + 1})" if not over else "var(--warn)"
            opacity = 1 if not over else (1, .82, .66, .5)[min(i, 3)]
            length = r * math.radians(a1 - a0)
            segs.append(
                f"<path class='seg' d='{_arc(cx, cy, r, a0, a1)}' "
                f"style='stroke:{colour};opacity:{opacity};--len:{length:.1f};"
                f"animation-delay:{len(segs) * 110}ms'/>")
        a += sweep

    left = goal - consumed
    num = fmt(abs(left))
    if over:
        lbl = i18n.tf("kcal over", "ক্যালরি বেশি")
    else:
        lbl = i18n.tf("kcal left", "ক্যালরি বাকি")
    of = i18n.tf(f"{fmt(consumed)} of {fmt(goal)} eaten", f"খাওয়া {fmt(consumed)} / {fmt(goal)}")
    aria = esc(f"{num} {lbl}. {of}")

    strip = ""
    for i, (name, kcal) in enumerate(meals[:4]):
        sw = f"background:var(--meal-{i + 1})" if kcal > 0 and not over else (
            "background:var(--warn)" if kcal > 0 else "")
        val = f"<b class='ns-n'>{fmt(kcal)}</b>" if kcal > 0 else "<b class='none'>–</b>"
        strip += f"<div class='ns-meal'><i style='{sw}'></i><span>{t(name)}</span>{val}</div>"

    html(
        f"<div class='ns-plate-wrap' role='img' aria-label='{aria}'>"
        f"<div class='ns-plate'><svg viewBox='0 0 240 240' aria-hidden='true'>"
        f"<circle class='rim' cx='120' cy='120' r='118'/>"
        f"<circle class='track' cx='120' cy='120' r='{r}'/>"
        f"<circle class='well' cx='120' cy='120' r='85'/>"
        + "".join(segs) +
        f"</svg><div class='ns-plate-center'>"
        f"<div class='ns-plate-num ns-n{' over' if over else ''}'>{num}</div>"
        f"<div class='ns-plate-lbl'>{lbl}</div><div class='ns-plate-of'>{of}</div></div></div>"
        f"<div class='ns-meals'>{strip}</div></div>"
    )


def glass(have: float, goal: float, width: int = 120, uid: str = "g") -> str:
    """A tumbler filled to today's share of the water goal (SVG markup)."""
    frac = max(0.0, min(1.0, (have or 0) / max(1.0, goal or 1)))
    top, bottom = 8, 146
    h = (bottom - top) * frac
    shape = "M14 8 H106 L95 137 Q94 146 85 146 H35 Q26 146 25 137 Z"
    height = int(width * 154 / 120)
    fill = (f"<rect class='fill' x='0' y='{bottom - h:.1f}' width='120' height='{h + 2:.1f}'/>"
            if h > 0.5 else "")
    return (f"<svg width='{width}' height='{height}' viewBox='0 0 120 154' aria-hidden='true'>"
            f"<defs><clipPath id='clip-{uid}'><path d='{shape}'/></clipPath></defs>"
            f"<path class='body' d='{shape}'/><g clip-path='url(#clip-{uid})'>{fill}</g>"
            f"<path class='edge' d='{shape}'/></svg>")


def macro_bars(totals: dict, goals: dict) -> None:
    from core.i18n import t, loc
    rows = [
        ("Protein", totals.get("protein", 0), goals.get("protein_g", 1), "var(--protein)"),
        ("Carbs", totals.get("carbs", 0), goals.get("carbs_g", 1), "var(--carbs)"),
        ("Fat", totals.get("fat", 0), goals.get("fat_g", 1), "var(--fat)"),
        ("Fiber", totals.get("fiber", 0), max(25, goals.get("fiber_g", 25)), "var(--fiber)"),
    ]
    out = "<div class='ns-macros'>"
    for name, val, goal, col in rows:
        pct = min(100, round(val / goal * 100)) if goal else 0
        over = " style='color:var(--warn)'" if goal and val > goal * 1.05 and name != "Fiber" else ""
        out += (f"<div><div class='ns-macro-top'><span>{t(name)}</span>"
                f"<em><b class='ns-n'{over}>{loc(str(int(val)))}</b> / {loc(f'{int(goal)} g')}</em></div>"
                f"<div class='ns-track'><i style='width:{pct}%;background:{col}'></i></div></div>")
    html(out + "</div>")


def stats(items: list[tuple]) -> None:
    """Figures in a 2-column hairline grid. items: [(label, value, unit, tone)]."""
    from core.i18n import loc, unit as unit_label
    cells = ""
    for it in items:
        label, value = it[0], it[1]
        unit = it[2] if len(it) > 2 else ""
        tone = it[3] if len(it) > 3 else ""
        u = f"<small>{unit_label(unit)}</small>" if unit else ""
        cells += (f"<div><span class='k'>{label}</span>"
                  f"<span class='v ns-n {tone}'>{loc(str(value))}{u}</span></div>")
    html(f"<div class='ns-stats'>{cells}</div>")



def progress(frac: float, colour: str = "var(--leaf)") -> str:
    pct = max(0, min(100, round((frac or 0) * 100)))
    return f"<div class='ns-track'><i style='width:{pct}%;background:{colour}'></i></div>"


# --------------------------------- charts ------------------------------------
def _style(fig, p, h=None):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=p["ink2"], family="Anek Bangla, sans-serif", size=12),
        margin=dict(l=4, r=4, t=8, b=4), showlegend=False,
        hoverlabel=dict(bgcolor=p["ink"], font=dict(color=p["paper"], family="Anek Bangla, sans-serif"),
                        bordercolor=p["ink"]),
        bargap=0.35,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, ticks="", automargin=True,
                     tickfont=dict(color=p["ink3"], size=11), fixedrange=True)
    fig.update_yaxes(showgrid=True, gridcolor=_rgba(p["ink"], 0.07), zeroline=False, showline=False,
                     ticks="", tickfont=dict(color=p["ink3"], size=11), fixedrange=True, nticks=4,
                     automargin=True)
    if h:
        fig.update_layout(height=h)
    return fig


def _show(fig) -> None:
    st.plotly_chart(fig, width="stretch", theme=None,
                    config={"displayModeBar": False, "staticPlot": False})


def day_bars(labels: list[str], values: list[float], goal: float, p: dict, unit: str = "kcal",
             colour: str | None = None, height: int = 210) -> None:
    """Daily totals as bars against a dotted goal line; days over the goal turn warm."""
    base = colour or p["leaf"]

    def tint(v):
        if v <= 0:
            return _rgba(base, 0.25)
        if unit == "kcal":                       # calories: over the goal turns warm
            return p["warn"] if v > goal * 1.08 else base
        return base if v >= goal else _rgba(base, 0.5)   # water: full colour once the goal is met

    colours = [tint(v) for v in values]
    fig = go.Figure(go.Bar(x=labels, y=values, marker_color=colours, marker_line_width=0,
                           marker_cornerradius=5, width=0.58,
                           hovertemplate="%{y:,.0f} " + unit + "<extra></extra>"))
    if goal:
        fig.add_hline(y=goal, line_dash="dot", line_width=1.5, line_color=p["ink3"])
    _style(fig, p, height)
    _show(fig)



def trend_line(dates, values, p: dict, color=None, fill=True, height=210, target=None, unit="") -> None:
    color = color or p["leaf"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=values, mode="lines+markers",
        line=dict(color=color, width=2.5, shape="spline", smoothing=0.6),
        marker=dict(size=6, color=color, line=dict(color=p["surface"], width=1.5)),
        fill="tozeroy" if fill else None, fillcolor=_rgba(color, 0.08),
        hovertemplate="%{y:.0f}" + unit + "<extra></extra>",
    ))
    if target:
        fig.add_hline(y=target, line_dash="dot", line_width=1.5, line_color=p["ink3"])
    _style(fig, p, height)
    _show(fig)


def weight_progress_chart(dates, values, target, p: dict, height=240) -> None:
    """Weight over time with the y-axis zoomed to the real range, the target
    marked, and the first and latest weigh-ins labelled."""
    from core import i18n
    vals = [float(v) for v in values]
    anchors = vals + ([float(target)] if target is not None else [])
    span = max(anchors) - min(anchors)
    lo = min(anchors) - max(1.0, span * 0.15)
    hi = max(anchors) + max(2.2, span * 0.35)
    fig = go.Figure()
    if target is not None:
        fig.add_hrect(y0=target - 0.4, y1=target + 0.4, fillcolor=_rgba(p["leaf"], 0.10), line_width=0)
        fig.add_hline(y=target, line_dash="dot", line_width=1.5, line_color=p["leaf"],
                      annotation_text=i18n.tf(f"target {target:g} kg", f"লক্ষ্য {target:g} কেজি"),
                      annotation_position="bottom right", annotation_font=dict(color=p["leaf"], size=11))
    fig.add_trace(go.Scatter(
        x=dates, y=vals, mode="lines+markers",
        line=dict(color=p["ink"], width=2.5, shape="spline", smoothing=0.5),
        marker=dict(size=7, color=p["surface"], line=dict(color=p["ink"], width=2)),
        hovertemplate="%{x}: %{y:.1f} kg<extra></extra>",
    ))
    fig.add_annotation(x=dates[-1], y=vals[-1], text=f"<b>{vals[-1]:g}</b>", showarrow=False,
                       yshift=16, font=dict(color=p["ink"], size=13))
    if len(vals) > 1:
        fig.add_annotation(x=dates[0], y=vals[0], text=f"{vals[0]:g}", showarrow=False,
                           yshift=16, font=dict(color=p["ink3"], size=12))
    _style(fig, p, height)
    fig.update_yaxes(range=[lo, hi], ticksuffix=" " + i18n.unit("kg"))
    fig.update_layout(margin=dict(l=4, r=8, t=14, b=4))
    _show(fig)


def macro_split(protein_g: float, carbs_g: float, fat_g: float) -> None:
    """Share of calories from each macro, as one stacked bar with figures below."""
    from core.i18n import t, loc
    kc = [("Protein", protein_g * 4, "var(--protein)"), ("Carbs", carbs_g * 4, "var(--carbs)"),
          ("Fat", fat_g * 9, "var(--fat)")]
    total = sum(v for _, v, _ in kc) or 1
    bar = "".join(f"<i style='width:{v / total * 100:.1f}%;background:{c}'></i>" for _, v, c in kc if v > 0)
    legend = "".join(
        f"<div><span><i style='background:{c}'></i>{t(n)}</span>"
        f"<b class='ns-n'>{loc(str(round(v / total * 100)))}%</b></div>" for n, v, c in kc)
    html(f"<div class='ns-split'>{bar}</div><div class='ns-split-legend'>{legend}</div>")


def _rgba(hex_color: str, a: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{a})"


# ------------------------------- celebration ---------------------------------
def celebrate(new_achievements: list[dict]) -> None:
    from core.i18n import t, tf
    for a in new_achievements or []:
        st.toast(tf(f"Badge earned: {a['name']}", f"নতুন ব্যাজ: {t(a['name'])}"),
                 icon=":material/military_tech:")


# ---------------------------- shareable summary ------------------------------
_RECAP_KEYS = ("consumed", "calorie_goal", "protein", "protein_goal", "carbs", "carbs_goal",
               "fat", "fat_goal", "water", "water_goal", "streak")


def daily_recap_image(ctx: dict) -> bytes:
    """Today's summary as a PNG. Drawing takes ~70 ms, so the result is cached
    for the same day and the same figures instead of redrawn on every rerun."""
    return _recap_cached(db.today(), tuple((k, ctx.get(k, 0)) for k in _RECAP_KEYS))


@st.cache_data(max_entries=16, show_spinner=False)
def _recap_cached(day: str, figures: tuple) -> bytes:
    return _draw_recap(dict(figures))


def _draw_recap(ctx: dict) -> bytes:
    """Today's summary as a 1080×1080 PNG in the app's light palette."""
    import io
    import os
    import datetime as dt
    from PIL import Image, ImageDraw, ImageFont

    p = T.LIGHT
    W = H = 1080
    img = Image.new("RGB", (W, H), p["paper"])
    d = ImageDraw.Draw(img)
    font_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "static", "fonts", "anek-bangla-latin.woff2")

    def font(size, weight=500, width=100):
        try:
            f = ImageFont.truetype(font_path, size)
            try:
                f.set_variation_by_axes([weight, width])
            except Exception:
                pass
            return f
        except Exception:
            try:
                return ImageFont.load_default(size=size)
            except TypeError:
                return ImageFont.load_default()

    def rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    ink, ink2, ink3 = rgb(p["ink"]), rgb(p["ink2"]), rgb(p["ink3"])
    # card
    d.rounded_rectangle([60, 60, W - 60, H - 60], radius=48, fill=rgb(p["surface"]), outline=rgb(p["line"]), width=2)
    d.text((110, 110), "MacroLens AI", font=font(46, 680), fill=ink)
    d.text((110, 170), dt.date.today().strftime("%A, %d %B %Y"), font=font(30, 450), fill=ink2)

    # the plate
    cal, goal = int(ctx.get("consumed", 0)), int(ctx.get("calorie_goal", 0) or 0) or 1
    left = goal - cal
    box = [110, 250, 530, 670]
    d.ellipse(box, fill=rgb(p["surface"]), outline=rgb(p["line"]), width=2)
    ring = [138, 278, 502, 642]
    d.arc(ring, 0, 360, fill=rgb(p["steel"]), width=30)
    frac = min(1.0, cal / goal)
    if frac > 0:
        colour = rgb(p["warn"]) if cal > goal else rgb(p["leaf"])
        d.arc(ring, -90, -90 + 360 * frac, fill=colour, width=30)
    d.ellipse([168, 308, 472, 612], fill=rgb(p["sunken"]))
    big = f"{abs(left):,}"
    f_big = font(118, 600, 75)
    tw = d.textlength(big, font=f_big)
    d.text((320 - tw / 2, 372), big, font=f_big, fill=rgb(p["warn"]) if left < 0 else ink)
    lbl = "kcal over" if left < 0 else "kcal left"
    f_lbl = font(30, 520)
    d.text((320 - d.textlength(lbl, font=f_lbl) / 2, 522), lbl, font=f_lbl, fill=ink2)

    # macros
    y = 270
    for name, val, g, col in (
        ("Protein", ctx.get("protein", 0), ctx.get("protein_goal", 0), p["protein"]),
        ("Carbs", ctx.get("carbs", 0), ctx.get("carbs_goal", 0), p["carbs"]),
        ("Fat", ctx.get("fat", 0), ctx.get("fat_goal", 0), p["fat"]),
    ):
        d.text((600, y), name, font=font(30, 560), fill=ink)
        val_txt = f"{int(val)} / {int(g)} g"
        f_val = font(30, 450)
        d.text((W - 110 - d.textlength(val_txt, font=f_val), y), val_txt, font=f_val, fill=ink2)
        d.rounded_rectangle([600, y + 48, W - 110, y + 60], radius=6, fill=rgb(p["steel"]))
        fr = min(1.0, (val / g) if g else 0)
        if fr > 0:
            d.rounded_rectangle([600, y + 48, 600 + (W - 710) * fr, y + 60], radius=6, fill=rgb(col))
        y += 120

    # footer figures
    d.line([110, 760, W - 110, 760], fill=rgb(p["line"]), width=2)
    figs = [(f"{int(cal):,}", "kcal eaten"),
            (f"{int(ctx.get('water', 0)):,}", f"of {int(ctx.get('water_goal', 0)):,} ml water"),
            (f"{int(ctx.get('streak', 0))}", "day streak")]
    x = 110
    for val, cap in figs:
        d.text((x, 800), val, font=font(84, 600, 75), fill=ink)
        d.text((x, 905), cap, font=font(26, 480), fill=ink3)
        x += 300
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
