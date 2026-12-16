"""
MacroLens AI design system.

The day is drawn as a thali (a steel plate) that fills meal by meal, so the
palette comes from that table: banana-leaf green for progress and actions,
turmeric for the one warm accent (the scan button, streaks), cool steel
neutrals for surfaces. One typeface, Anek Bangla, covers English and Bangla;
its width axis gives the condensed numerals used for every figure.

`palette(mode)` returns the colour tokens (also used by the Plotly charts) and
`inject_css(mode, scale)` returns the stylesheet. Light is Streamlit's base theme
(.streamlit/config.toml); every widget is repainted from the CSS variables below,
so the dark theme covers native widgets too.
"""
from __future__ import annotations

LIGHT = {
    "paper": "#F1F3EE", "surface": "#FFFFFF", "sunken": "#F6F8F4",
    "steel": "#E2E7DF", "line": "#DCE2D8", "line2": "#C7D0C3",
    "ink": "#14221A", "ink2": "#4C5A52", "ink3": "#627069",
    "leaf": "#1B6A45", "leaf_hover": "#14563A", "leaf_ink": "#FFFFFF", "leaf_tint": "#E1EFE6",
    "turmeric": "#E3A112", "turmeric_ink": "#241A00", "turmeric_tint": "#FAEFD3",
    "warn": "#C4471D", "warn_tint": "#F9E6DD",
    "protein": "#A63A6E", "carbs": "#C68A0E", "fat": "#5A64B5", "fiber": "#3E8A5B",
    "water": "#2A7BB3", "water_tint": "#DCEBF5",
    "meal": ["#4FA277", "#2F8A5C", "#1B6A45", "#0F4A2F"],
    "bar": "rgba(241,243,238,.88)", "toast_icon": "#8BD6AB",
    "shadow": "0 1px 2px rgba(20,34,26,.06), 0 10px 28px rgba(20,34,26,.10)",
    "scrim": "rgba(14,24,18,.42)",
}
DARK = {
    "paper": "#0E1812", "surface": "#15221A", "sunken": "#1A2920",
    "steel": "#24352B", "line": "#24352C", "line2": "#35493D",
    "ink": "#E7EEE8", "ink2": "#A2B1A8", "ink3": "#7E8F84",
    "leaf": "#5DBA87", "leaf_hover": "#74C89A", "leaf_ink": "#06150D", "leaf_tint": "#183626",
    "turmeric": "#F0B23A", "turmeric_ink": "#211700", "turmeric_tint": "#3A2D10",
    "warn": "#F07A48", "warn_tint": "#3B2117",
    "protein": "#E07BAE", "carbs": "#E8B44C", "fat": "#929BEE", "fiber": "#6CC395",
    "water": "#5AAFE6", "water_tint": "#16324A",
    "meal": ["#9AD8B5", "#6CC196", "#46A574", "#2E8558"],
    "bar": "rgba(14,24,18,.86)", "toast_icon": "#1B6A45",
    "shadow": "0 1px 2px rgba(0,0,0,.35), 0 12px 32px rgba(0,0,0,.40)",
    "scrim": "rgba(0,0,0,.55)",
}

FONT = "'Anek Bangla', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif"


def palette(mode: str = "light") -> dict:
    """Colour tokens for the active theme, plus the older key names
    (accent, text, muted, surface2, bg, border, gold) some callers still use."""
    p = dict(DARK if mode == "dark" else LIGHT)
    p.update({
        "mode": "dark" if mode == "dark" else "light",
        "accent": p["leaf"], "accent2": p["leaf_hover"], "text": p["ink"],
        "muted": p["ink2"], "surface2": p["steel"], "bg": p["paper"],
        "border": p["line"], "gold": p["turmeric"],
    })
    return p


def _vars(p: dict) -> str:
    meal = "".join(f"--meal-{i + 1}:{c};" for i, c in enumerate(p["meal"]))
    return (
        f"--paper:{p['paper']};--surface:{p['surface']};--sunken:{p['sunken']};"
        f"--steel:{p['steel']};--line:{p['line']};--line-2:{p['line2']};"
        f"--ink:{p['ink']};--ink-2:{p['ink2']};--ink-3:{p['ink3']};"
        f"--leaf:{p['leaf']};--leaf-hover:{p['leaf_hover']};--leaf-ink:{p['leaf_ink']};"
        f"--leaf-tint:{p['leaf_tint']};--turmeric:{p['turmeric']};"
        f"--turmeric-ink:{p['turmeric_ink']};--turmeric-tint:{p['turmeric_tint']};"
        f"--warn:{p['warn']};--warn-tint:{p['warn_tint']};"
        f"--protein:{p['protein']};--carbs:{p['carbs']};--fat:{p['fat']};"
        f"--fiber:{p['fiber']};--water:{p['water']};--water-tint:{p['water_tint']};"
        f"{meal}--bar:{p['bar']};--toast-icon:{p['toast_icon']};"
        f"--shadow:{p['shadow']};--scrim:{p['scrim']};--font:{FONT};"
    )


def inject_css(mode: str = "light", scale: float = 1.0) -> str:
    """Return the <style> block for the active theme.

    `scale` is the accessibility text-size multiplier (1.0 = normal); it sets the
    root font size, so rem-based text and most of the UI grows with it.
    """
    p = palette(mode)
    root_px = round(16 * float(scale or 1.0))
    scheme = "dark" if p["mode"] == "dark" else "light"
    return (f"<style>:root{{{_vars(p)}color-scheme:{scheme};}}"
            f"html{{font-size:{root_px}px!important;}}{CSS}</style>")


CSS = r"""
/* ============================== canvas ============================== */
html, body { background: var(--paper) !important; }
.stApp, [data-testid="stApp"], [data-testid="stAppViewContainer"], [data-testid="stMain"] {
  background: var(--paper) !important; color: var(--ink);
}
.stApp { font-family: var(--font); -webkit-font-smoothing: antialiased; }
[data-testid="stHeader"] { background: transparent !important; pointer-events: none; }
[data-testid="stToolbar"], [data-testid="stStatusWidget"], [data-testid="stAppDeployButton"],
[data-testid="stMainMenu"], [data-testid="stDecoration"] { display: none !important; }
#MainMenu, footer { visibility: hidden; }
/* Streamlit Community Cloud adds a badge and avatar to deployed apps only; they
   would sit on top of the bottom navigation. */
[class*="viewerBadge"], [class*="profileContainer"], [class*="profilePreview"],
[class*="profileImage"], [class*="profileText"], [data-testid="stAppViewerBadge"],
a[href*="share.streamlit.io"], a[href*="streamlit.io/cloud"] { display: none !important; }

/* phone-width column; the padding clears the fixed top bar and bottom nav */
[data-testid="stMainBlockContainer"] {
  max-width: 520px !important;
  padding: calc(76px + env(safe-area-inset-top)) 20px calc(118px + env(safe-area-inset-bottom)) !important;
}
:is(.stApp, [data-testid="stDialog"]) :is(p, li) { color: var(--ink); }
/* Streamlit pulls every markdown block up by 1rem to absorb a trailing <p> margin;
   blocks of HTML (cards, grids, the plate) have no such margin, so undo it */
[data-testid="stMarkdown"] [data-testid="stMarkdownContainer"]:has(> :last-child:not(p, ul, ol, h1, h2, h3, h4, h5, h6, blockquote, pre, table, hr)) {
  margin-bottom: 0 !important;
}
/* rows that stay side by side on phones (st.columns(wrap=False)) may shrink freely */
[data-testid="stColumn"] { min-width: 0 !important; }
.stMarkdown p { line-height: 1.55; }
.stApp a { color: var(--leaf); text-underline-offset: 3px; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
  font-family: var(--font) !important; color: var(--ink) !important;
  font-weight: 650 !important; letter-spacing: -.01em;
}
.stApp strong, .stApp b { font-weight: 640; }
::selection { background: var(--leaf-tint); color: var(--ink); }
:is(.stApp, [data-testid="stDialog"]) :focus-visible { outline: 2px solid var(--leaf) !important; outline-offset: 2px !important; }
/* text fields show focus on their whole box (see :focus-within below), not on the inner input */
:is(.stApp, [data-testid="stDialog"]) :is(input, textarea):focus-visible, [data-testid="stChatInputTextArea"]:focus-visible {
  outline: none !important;
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
  color: var(--ink-2) !important; font-size: .875rem !important; line-height: 1.45;
}
[data-testid="stWidgetLabel"] p {
  color: var(--ink-2) !important; font-size: .875rem !important; font-weight: 520 !important;
}
[data-testid="stTooltipIcon"], [data-testid="stTooltipHoverTarget"] svg { color: var(--ink-3) !important; }
hr, [data-testid="stDivider"] hr { border-color: var(--line) !important; }

/* ============================== buttons ============================= */
/* Base and variant rules sit inside :where() so they carry no specificity:
   they still beat Streamlit's own styles (they are !important) but every
   key-scoped rule further down (nav, chips, toggles) overrides them. */
:where(.stApp button[data-testid^="stBaseButton"]) {
  font-family: var(--font) !important; font-weight: 560; border-radius: 12px !important;
  min-height: 44px; box-shadow: none !important;
  transition: background-color .15s ease, border-color .15s ease, color .15s ease, transform .08s ease;
}
:where(.stApp button[data-testid^="stBaseButton"]) p { font-weight: inherit; font-size: .9375rem; color: inherit !important; }
:where(.stApp button[data-testid^="stBaseButton"]:active:not(:disabled)) { transform: scale(.98); }
:where(.stApp button[data-testid^="stBaseButton"]:disabled) { opacity: .42; }
:where([data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"]) {
  background: var(--surface) !important; color: var(--ink) !important; border: 1px solid var(--line-2) !important;
}
:where([data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"]):where(:hover:not(:disabled)) {
  background: var(--sunken) !important; border-color: var(--ink-3) !important; color: var(--ink) !important;
}
:where([data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]) {
  background: var(--leaf) !important; color: var(--leaf-ink) !important; border: 1px solid var(--leaf) !important;
}
:where([data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]):where(:hover:not(:disabled)) {
  background: var(--leaf-hover) !important; border-color: var(--leaf-hover) !important; color: var(--leaf-ink) !important;
}
:where([data-testid="stBaseButton-tertiary"]) {
  background: transparent !important; color: var(--leaf) !important; border: none !important;
  min-height: 36px; padding: 4px 6px !important;
}
:where([data-testid="stBaseButton-tertiary"]):where(:hover:not(:disabled)) { color: var(--ink) !important; }
:where(.stApp button) [data-testid="stIconMaterial"] { color: inherit !important; }

/* icon-only buttons: keys that start with ib_ keep their text label for screen
   readers but show only the icon */
[class*="st-key-ib_"] button {
  min-height: 38px !important; height: 38px; width: 38px; min-width: 38px; padding: 0 !important;
  border-radius: 10px !important; display: inline-flex; align-items: center; justify-content: center;
}
[class*="st-key-ib_"] button [data-testid="stMarkdownContainer"] {
  position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap;
}
[class*="st-key-ib_"] button [data-testid="stIconMaterial"] { font-size: 20px !important; }
[class*="st-key-row_"] [class*="st-key-ib_"] button { height: 32px; width: 32px; min-width: 32px; min-height: 32px !important; border-radius: 9px !important; }
[class*="st-key-row_"] [class*="st-key-ib_"] button [data-testid="stIconMaterial"] { font-size: 18px !important; }
[class*="st-key-ib_del"] button { color: var(--ink-3) !important; border-color: transparent !important; background: transparent !important; }
[class*="st-key-ib_del"] button:hover { color: var(--warn) !important; background: var(--warn-tint) !important; }

/* ============================== fields ============================== */
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"],
[data-testid="stDateInputField"], [data-testid="stSelectbox"] [role="group"],
[data-testid="stTextAreaRootElement"], [data-testid="stTextArea"] textarea {
  background: var(--sunken) !important; border: 1px solid var(--line) !important;
  border-radius: 12px !important; color: var(--ink) !important;
  transition: border-color .15s ease, box-shadow .15s ease;
}
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within,
[data-testid="stDateInputField"]:focus-within, [data-testid="stSelectbox"] [role="group"]:focus-within,
[data-testid="stTextAreaRootElement"]:focus-within {
  border-color: var(--leaf) !important; box-shadow: 0 0 0 3px var(--leaf-tint) !important;
}
:is(.stApp, [data-testid="stDialog"]) :is(input, textarea) {
  color: var(--ink) !important; -webkit-text-fill-color: var(--ink); font-family: var(--font) !important;
  font-size: 1rem !important; background: transparent !important; caret-color: var(--leaf);
}
:is(.stApp, [data-testid="stDialog"]) :is(input, textarea)::placeholder { color: var(--ink-3) !important; -webkit-text-fill-color: var(--ink-3); opacity: 1; }
[data-testid="stNumberInputContainer"] button {
  background: transparent !important; color: var(--ink-2) !important; border: none !important;
}
[data-testid="stNumberInputContainer"] button:hover { background: var(--steel) !important; color: var(--ink) !important; }
[data-testid="stTextInputIcon"], [data-testid="stSelectbox"] [role="group"] button,
[data-testid="stDateInputCalendarButton"] { color: var(--ink-3) !important; background: transparent !important; }
[data-testid="stDateInputField"] span { color: var(--ink) !important; }
/* menus and pop-ups (selectbox list, date picker, tooltips) live outside the app root */
[role="listbox"] {
  background: var(--surface) !important; color: var(--ink) !important;
  border: 1px solid var(--line) !important; border-radius: 12px !important; box-shadow: var(--shadow) !important;
}
[role="listbox"] [role="option"] { color: var(--ink) !important; background: transparent !important; }
[role="listbox"] [role="option"][data-focused="true"], [role="listbox"] [role="option"]:hover { background: var(--sunken) !important; }
[role="listbox"] [role="option"][aria-selected="true"] { color: var(--leaf) !important; font-weight: 600; }
[data-testid="stDateInputPopover"], [data-testid="stDateInputCalendar"], [role="dialog"]:has([role="grid"]) {
  background: var(--surface) !important; color: var(--ink) !important;
  border: 1px solid var(--line) !important; border-radius: 16px !important; box-shadow: var(--shadow) !important;
}
[role="grid"] td, [role="grid"] th, [role="grid"] [role="button"], [role="grid"] [role="gridcell"] { color: var(--ink) !important; }
[role="grid"] [data-selected="true"], [role="grid"] [aria-selected="true"] > * {
  background: var(--leaf) !important; color: var(--leaf-ink) !important;
}
[role="tooltip"], [data-testid="stTooltipContent"] {
  background: var(--ink) !important; color: var(--paper) !important; border-radius: 10px !important; border: none !important;
}
[role="tooltip"] p, [data-testid="stTooltipContent"] p { color: var(--paper) !important; font-size: .8125rem; }

/* ========================== choice widgets ========================== */
[data-testid="stButtonGroup"] { gap: 6px !important; }
[data-testid="stButtonGroup"] button { font-family: var(--font) !important; box-shadow: none !important; }
[data-testid="stButtonGroup"] button p { color: inherit !important; font-size: .875rem !important; font-weight: 560; white-space: nowrap; }
[data-testid="stButtonGroup"] button[data-variant="segmented_control"] {
  background: var(--surface) !important; color: var(--ink-2) !important;
  border: 1px solid var(--line-2) !important; min-height: 38px; padding: 0 14px !important;
}
[data-testid="stButtonGroup"] button[data-variant="segmented_control"][aria-checked="true"] {
  background: var(--ink) !important; color: var(--paper) !important; border-color: var(--ink) !important;
}
[data-testid="stButtonGroup"] button[data-variant="pills"] {
  border-radius: 999px !important; background: var(--surface) !important; color: var(--ink-2) !important;
  border: 1px solid var(--line-2) !important; min-height: 36px; padding: 0 14px !important;
}
[data-testid="stButtonGroup"] button[data-variant="pills"][aria-checked="true"] {
  background: var(--leaf-tint) !important; color: var(--leaf) !important; border-color: var(--leaf) !important;
}
[data-testid="stCheckbox"] p { color: var(--ink) !important; }
[data-testid="stCheckbox"] label > div:first-of-type {
  border-color: var(--line-2) !important; background-color: var(--surface) !important;
}
[data-testid="stCheckbox"][data-selected="true"] label > div:first-of-type {
  background-color: var(--leaf) !important; border-color: var(--leaf) !important; color: var(--leaf-ink) !important;
}
[data-testid="stCheckbox"]:has(input[role="switch"]) label > div:first-of-type {
  background-color: var(--steel) !important; border-color: var(--steel) !important;
}
[data-testid="stCheckbox"][data-selected="true"]:has(input[role="switch"]) label > div:first-of-type {
  background-color: var(--leaf) !important; border-color: var(--leaf) !important;
}
[data-testid="stCheckbox"]:has(input[role="switch"]) label > div:first-of-type > div { background: #FFFFFF !important; }
[data-testid="stRadioOption"] p { color: var(--ink) !important; }

/* ============================ containers ============================ */
[data-testid="stExpander"] details {
  background: var(--surface) !important; border: 1px solid var(--line) !important; border-radius: 16px !important;
}
[data-testid="stExpander"] summary { padding: 14px 16px !important; border-radius: 16px; background: transparent !important; }
[data-testid="stExpander"] summary p { font-weight: 600 !important; color: var(--ink) !important; font-size: 1rem; }
[data-testid="stExpander"] summary:hover p, [data-testid="stExpander"] summary:hover [data-testid="stIconMaterial"] { color: var(--leaf) !important; }
[data-testid="stExpander"] summary [data-testid="stIconMaterial"] { color: var(--ink-3) !important; }
[data-testid="stExpanderDetails"] { padding: 2px 16px 16px !important; }
[data-testid="stTabs"] [role="tablist"] { border-bottom: 1px solid var(--line) !important; gap: 18px; }
[data-testid="stTab"] { color: var(--ink-3) !important; padding: 8px 2px !important; }
[data-testid="stTab"] p { color: inherit !important; font-weight: 580; font-size: .9375rem; }
[data-testid="stTab"][aria-selected="true"] { color: var(--ink) !important; }
[data-testid="stTab"][aria-selected="true"] > div[data-rac] { background: var(--leaf) !important; }
[data-testid="stForm"] { border: none !important; padding: 0 !important; background: transparent !important; }
[class*="st-key-ns_card"] {
  background: var(--surface); border: 1px solid var(--line); border-radius: 20px; padding: 16px;
}

/* ============================= feedback ============================= */
[data-testid="stProgressBarTrack"] { background: var(--steel) !important; height: 6px !important; border-radius: 999px !important; }
[data-testid="stProgressBarTrack"] > div { background: var(--leaf) !important; border-radius: 999px !important; }
[data-testid="stProgress"] p { color: var(--ink-2) !important; font-size: .875rem !important; }
[data-testid="stAlertContainer"] {
  background: var(--sunken) !important; color: var(--ink) !important; border: 1px solid var(--line) !important;
  border-radius: 14px !important;
}
[data-testid="stAlertContainer"] p { color: var(--ink) !important; }
[data-testid="stAlertContentWarning"] p, [data-testid="stAlertContentError"] p { color: var(--ink) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) [data-testid="stAlertContainer"],
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) [data-testid="stAlertContainer"] {
  background: var(--warn-tint) !important; border-color: transparent !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) [data-testid="stAlertContainer"] {
  background: var(--leaf-tint) !important; border-color: transparent !important;
}
[data-testid="stAlertContainer"] [data-testid="stIconMaterial"] { color: var(--ink-2) !important; }
[data-testid="stToastContainer"] { top: calc(66px + env(safe-area-inset-top)) !important; }
[data-testid="stToast"] {
  background: var(--ink) !important; color: var(--paper) !important; border: none !important;
  border-radius: 14px !important; box-shadow: var(--shadow) !important;
}
[data-testid="stToast"] p, [data-testid="stToastText"], [data-testid="stToast"] button { color: var(--paper) !important; }
[data-testid="stToastDynamicIcon"], [data-testid="stToast"] [data-testid="stIconMaterial"] { color: var(--toast-icon) !important; }
[data-testid="stSpinner"] p, [data-testid="stSpinner"] { color: var(--ink-2) !important; }
[data-testid="stDialog"] { background: var(--scrim) !important; }
[data-testid="stDialog"] section[role="dialog"] {
  background: var(--surface) !important; color: var(--ink) !important; border: 1px solid var(--line) !important;
  border-radius: 22px !important; box-shadow: var(--shadow) !important;
}
[data-testid="stDialog"] section[role="dialog"] h2 p { font-size: 1.125rem !important; font-weight: 650 !important; color: var(--ink) !important; }
[data-testid="stDialog"] section[role="dialog"] > button { color: var(--ink-2) !important; }

/* ============================ media input =========================== */
[data-testid="stFileUploaderDropzone"] {
  background: var(--sunken) !important; border: 1px dashed var(--line-2) !important; border-radius: 16px !important;
}
[data-testid="stFileUploaderDropzoneInstructions"], [data-testid="stFileUploaderDropzoneInstructions"] span { color: var(--ink-2) !important; }
[data-testid="stFileUploaderFile"], [data-testid="stFileUploaderFileName"] { color: var(--ink) !important; }
[data-testid="stCameraInput"] { border-radius: 16px; overflow: hidden; background: var(--sunken); border: 1px solid var(--line); }
[data-testid="stCameraInput"] video, [data-testid="stCameraInput"] img { border-radius: 0; }
[data-testid="stCameraInputWebcamComponent"] > div, [data-testid="stCameraInputWebcamStyledBox"] {
  background: var(--sunken) !important; color: var(--ink-3) !important;
}
[data-testid="stCameraInputWebcamComponent"] p { color: var(--ink-2) !important; }
[data-testid="stCameraInputButton"] {
  background: var(--surface) !important; color: var(--ink) !important; border: none !important;
  border-top: 1px solid var(--line) !important; border-radius: 0 !important; min-height: 46px;
  font-family: var(--font) !important; font-weight: 560;
}
[data-testid="stCameraInputButton"]:disabled { color: var(--ink-3) !important; }
[data-testid="stImage"] img { border-radius: 16px; }
[data-testid="stPlotlyChart"] { background: transparent !important; }

/* ================================ chat ============================== */
[data-testid="stChatMessage"] { background: transparent !important; padding: 0 !important; gap: 0 !important; margin: 2px 0; }
[data-testid^="stChatMessageAvatar"] { display: none !important; }
[data-testid="stChatMessageContent"] {
  background: var(--surface); border: 1px solid var(--line); border-radius: 18px 18px 18px 6px;
  padding: 10px 14px !important; max-width: 88%; flex: 0 1 auto !important; width: auto !important;
}
[data-testid="stChatMessageContent"] p { line-height: 1.5; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { justify-content: flex-end; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
  background: var(--leaf); border-color: var(--leaf); border-radius: 18px 18px 6px 18px; margin-left: auto;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] p,
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] li { color: var(--leaf-ink) !important; }
/* the chat box floats just above the bottom navigation */
[data-testid="stBottom"] {
  background: transparent !important; bottom: calc(76px + env(safe-area-inset-bottom)) !important; pointer-events: none;
}
[data-testid="stBottom"] > div { background: transparent !important; }
[data-testid="stBottomBlockContainer"] {
  max-width: 520px !important; margin: 0 auto; padding: 0 16px 10px !important;
  background: transparent !important; pointer-events: auto;
}
[data-testid="stChatInput"] {
  background: var(--surface) !important; border: 1px solid var(--line-2) !important;
  border-radius: 24px !important; box-shadow: var(--shadow) !important;
}
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] [data-rac] { background: transparent !important; border: none !important; box-shadow: none !important; }
[data-testid="stChatInputSubmitButton"] {
  background: var(--leaf) !important; color: var(--leaf-ink) !important; border-radius: 50% !important; border: none !important;
}
[data-testid="stChatInputSubmitButton"]:disabled { background: var(--steel) !important; color: var(--ink-3) !important; }
[data-testid="stAppViewContainer"]:has([data-testid="stChatInput"]) [data-testid="stMainBlockContainer"] {
  padding-bottom: calc(196px + env(safe-area-inset-bottom)) !important;
}

/* =========================== app chrome ============================= */
.st-key-ns_topbar {
  position: fixed !important; top: 0; left: 50%; transform: translateX(-50%);
  width: 100% !important; max-width: 520px; z-index: 999990;
  padding: calc(10px + env(safe-area-inset-top)) 14px 10px 18px;
  background: var(--bar); backdrop-filter: saturate(1.4) blur(14px); -webkit-backdrop-filter: saturate(1.4) blur(14px);
  border-bottom: 1px solid var(--line);
}
.st-key-ns_topbar [data-testid="stHorizontalBlock"] { align-items: center !important; gap: 6px !important; }
.st-key-ns_topbar [data-testid="stColumn"] { min-width: 0 !important; }
.st-key-brand button {
  padding: 0 !important; min-height: 36px; color: var(--ink) !important; justify-content: flex-start;
}
.st-key-brand button p { font-size: 1.1875rem !important; font-weight: 680 !important; letter-spacing: -.02em; }
.st-key-brand button[data-testid^="stBaseButton"]::before {
  content: ""; width: 24px; height: 24px; margin-right: 8px; flex: none;
  background: url("app/static/icon.png") center / contain no-repeat;
}
.st-key-lang_toggle, .st-key-theme_toggle { display: flex; justify-content: flex-end; }
.st-key-lang_toggle button {
  min-height: 34px !important; height: 34px; padding: 0 12px !important; border-radius: 999px !important;
  background: transparent !important; border: 1px solid var(--line-2) !important; color: var(--ink) !important;
}
.st-key-lang_toggle button p { font-size: .875rem !important; }
.st-key-theme_toggle button {
  min-height: 34px !important; height: 34px; width: 34px; min-width: 34px; padding: 0 !important;
  border-radius: 999px !important; background: transparent !important; border: 1px solid var(--line-2) !important;
  color: var(--ink) !important;
}
.st-key-lang_toggle button:hover, .st-key-theme_toggle button:hover { border-color: var(--ink-3) !important; background: var(--surface) !important; }
.st-key-theme_toggle button [data-testid="stMarkdownContainer"] {
  position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap;
}
.st-key-theme_toggle button [data-testid="stIconMaterial"] { font-size: 18px !important; }
/* a thin line under the top bar while the app is working */
.stApp[data-test-script-state="running"] .st-key-ns_topbar::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 2px; opacity: 0;
  background: linear-gradient(90deg, transparent 0%, var(--leaf) 50%, transparent 100%);
  background-size: 40% 100%; background-repeat: no-repeat;
  animation: ns-show .2s .35s forwards, ns-run 1.1s .35s linear infinite;
}

.st-key-ns_nav {
  position: fixed !important; bottom: 0; left: 50%; transform: translateX(-50%);
  width: 100% !important; max-width: 520px; z-index: 999980;
  padding: 6px 6px calc(6px + env(safe-area-inset-bottom));
  background: var(--bar); backdrop-filter: saturate(1.4) blur(14px); -webkit-backdrop-filter: saturate(1.4) blur(14px);
  border-top: 1px solid var(--line);
}
.st-key-ns_nav [data-testid="stHorizontalBlock"] { gap: 0 !important; align-items: flex-end !important; }
.st-key-ns_nav [data-testid="stColumn"] { min-width: 0 !important; }
.st-key-ns_nav button {
  background: transparent !important; border: none !important; color: var(--ink-3) !important;
  min-height: 54px !important; padding: 4px 0 !important; width: 100%;
}
.st-key-ns_nav button span[data-has-shortcut] { display: flex !important; flex-direction: column !important; align-items: center; gap: 3px; }
.st-key-ns_nav button p { font-size: .75rem !important; font-weight: 560 !important; }
.st-key-ns_nav button [data-testid="stIconMaterial"] { font-size: 24px !important; }
.st-key-ns_nav button:hover { color: var(--ink) !important; }
.st-key-ns_nav button[kind="primary"] { color: var(--ink) !important; }
.st-key-ns_nav button[kind="primary"] p { font-weight: 680 !important; }
.st-key-ns_nav .st-key-nav_scan button {
  width: 58px !important; height: 58px; min-height: 58px !important; border-radius: 50% !important;
  margin: -24px auto 2px; display: flex; padding: 0 !important;
  background: var(--turmeric) !important; color: var(--turmeric-ink) !important;
  box-shadow: 0 0 0 5px var(--paper), 0 6px 18px rgba(20,34,26,.18) !important;
}
.st-key-ns_nav .st-key-nav_scan button:hover { filter: brightness(1.05); color: var(--turmeric-ink) !important; }
.st-key-nav_scan button [data-testid="stMarkdownContainer"] {
  position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap;
}
.st-key-nav_scan button [data-testid="stIconMaterial"] { font-size: 27px !important; }

/* ============================ typography ============================ */
.ns-n { font-variation-settings: "wdth" 75; font-feature-settings: "tnum" 1, "lnum" 1; letter-spacing: -.005em; }
.ns-title { font-size: 1.75rem; line-height: 1.12; font-weight: 650; letter-spacing: -.02em; color: var(--ink); margin: 2px 0 4px; }
.ns-lede { font-size: .96875rem; line-height: 1.45; color: var(--ink-2); max-width: 34em; }
.ns-h2 { font-size: 1.125rem; font-weight: 640; color: var(--ink); letter-spacing: -.01em; margin: 6px 0 2px; }
.ns-sub { font-size: .875rem; color: var(--ink-2); line-height: 1.45; }
.ns-faint { color: var(--ink-3); }
.ns-ico {
  font-family: 'Material Symbols Rounded'; font-weight: normal; font-style: normal; font-size: 20px;
  line-height: 1; letter-spacing: normal; text-transform: none; display: inline-block; white-space: nowrap;
  direction: ltr; font-feature-settings: 'liga'; -webkit-font-smoothing: antialiased; vertical-align: middle;
}
.ns-head { margin: 0 0 4px; }
.ns-head .ns-date { font-size: .875rem; color: var(--ink-2); }

/* ============================ components ============================ */
.ns-surface { background: var(--surface); border: 1px solid var(--line); border-radius: 20px; padding: 16px; }
.ns-pills { display: flex; flex-wrap: wrap; gap: 6px; }
.ns-pill {
  display: inline-flex; align-items: center; gap: 5px; padding: 4px 10px; border-radius: 999px;
  font-size: .8125rem; font-weight: 540; line-height: 1.3; background: var(--surface); color: var(--ink-2);
  border: 1px solid var(--line);
}
.ns-pill .ns-ico { font-size: 15px; }
.ns-pill.good { background: var(--leaf-tint); color: var(--leaf); border-color: transparent; }
.ns-pill.warn { background: var(--warn-tint); color: var(--warn); border-color: transparent; }
.ns-pill.accent { background: var(--turmeric-tint); color: var(--ink); border-color: transparent; }
.ns-pill.accent .ns-ico { color: var(--turmeric); }
.ns-note {
  background: var(--sunken); border: 1px solid var(--line); border-radius: 14px; padding: 12px 14px;
  font-size: .9rem; color: var(--ink-2); line-height: 1.45;
}
.ns-note b { color: var(--ink); }
.ns-note.good { background: var(--leaf-tint); border-color: transparent; color: var(--ink); }
.ns-note.warm { background: var(--turmeric-tint); border-color: transparent; color: var(--ink); }
.ns-empty {
  text-align: center; padding: 28px 20px; border: 1px dashed var(--line-2); border-radius: 20px;
  color: var(--ink-2); font-size: .9375rem; line-height: 1.45;
}
.ns-empty .ns-ico { font-size: 30px; color: var(--ink-3); display: block; margin: 0 auto 8px; }
.ns-empty b { color: var(--ink); display: block; font-size: 1.0625rem; margin-bottom: 2px; }

/* the thali: today's calories, filled meal by meal */
.ns-plate-wrap { display: flex; flex-direction: column; align-items: center; }
.ns-plate { position: relative; width: min(100%, 272px); aspect-ratio: 1; margin: 4px auto 0; }
.ns-plate svg { width: 100%; height: 100%; display: block; overflow: visible; }
.ns-plate .rim { fill: var(--surface); stroke: var(--line); stroke-width: 1; }
.ns-plate .well { fill: var(--sunken); stroke: var(--line); stroke-width: 1; }
.ns-plate .track { fill: none; stroke: var(--steel); stroke-width: 15; }
.ns-plate .seg { fill: none; stroke-width: 15; stroke-dasharray: var(--len) var(--len); animation: ns-draw .75s cubic-bezier(.25,.8,.25,1) both; }
.ns-plate-center {
  position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; pointer-events: none;
}
.ns-plate-num { font-size: 4.25rem; line-height: .9; font-weight: 600; color: var(--ink); }
.ns-plate-num.over { color: var(--warn); }
.ns-plate-lbl { font-size: .9375rem; color: var(--ink-2); margin-top: 6px; font-weight: 520; }
.ns-plate-of { font-size: .8125rem; color: var(--ink-3); margin-top: 2px; max-width: 62%; line-height: 1.3; text-wrap: balance; }
.ns-meals { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; width: 100%; margin-top: 14px; }
.ns-meal { display: flex; flex-direction: column; align-items: center; gap: 2px; min-width: 0; }
.ns-meal i { width: 18px; height: 4px; border-radius: 2px; background: var(--steel); margin-bottom: 4px; }
.ns-meal span { font-size: .75rem; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
.ns-meal b { font-size: 1.125rem; font-weight: 600; color: var(--ink); }
.ns-meal b.none { color: var(--ink-3); font-weight: 500; }

/* macros */
.ns-macros { display: flex; flex-direction: column; gap: 14px; }
.ns-macro-top { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; }
.ns-macro-top span { font-size: .9375rem; font-weight: 560; color: var(--ink); }
.ns-macro-top em { font-style: normal; font-size: .875rem; color: var(--ink-2); }
.ns-macro-top em b { font-size: 1.0625rem; color: var(--ink); font-weight: 600; }
.ns-track { height: 6px; border-radius: 999px; background: var(--steel); overflow: hidden; }
.ns-track > i { display: block; height: 100%; border-radius: 999px; }

/* figures in a hairline grid */
.ns-stats {
  display: grid; grid-template-columns: 1fr 1fr; gap: 1px; background: var(--line);
  border: 1px solid var(--line); border-radius: 18px; overflow: hidden;
}
.ns-stats > div { background: var(--surface); padding: 13px 15px 12px; display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.ns-stats .k { font-size: .8125rem; color: var(--ink-2); }
.ns-stats .v { font-size: 1.75rem; line-height: 1.05; font-weight: 600; color: var(--ink); }
.ns-stats .v small { font-size: .9375rem; font-weight: 500; color: var(--ink-2); margin-left: 3px; font-variation-settings: "wdth" 100; }
.ns-stats .v.good { color: var(--leaf); }
.ns-stats .v.warn { color: var(--warn); }

/* food rows */
.ns-food { display: flex; align-items: center; gap: 12px; min-width: 0; padding: 2px 0; }
.ns-food-main { min-width: 0; flex: 1; }
.ns-food-name { font-weight: 580; color: var(--ink); line-height: 1.25; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
.ns-food-meta { display: flex; flex-wrap: wrap; column-gap: 10px; row-gap: 0; font-size: .8125rem; color: var(--ink-3); margin-top: 1px; }
.ns-food-meta .kc { color: var(--ink-2); font-weight: 560; }
.ns-food-macros { display: flex; flex-wrap: wrap; column-gap: 9px; font-size: .75rem; color: var(--ink-3); margin-top: 1px; }
.ns-food-macros b { font-weight: 560; color: var(--ink-2); }
.ns-thumb {
  position: relative; flex: none; display: inline-flex; align-items: center; justify-content: center;
  border-radius: 10px; overflow: hidden; background: var(--steel); color: var(--ink-2); font-weight: 600;
}
.ns-thumb .ph { position: absolute; inset: 0; background-size: cover; background-position: center; }
.ns-thumb a { position: absolute; inset: 0; cursor: zoom-in; }
.ns-rows { display: flex; flex-direction: column; }
.ns-rows > .ns-food { padding: 10px 0; border-top: 1px solid var(--line); }
.ns-rows > .ns-food:first-child { border-top: none; }
.ns-meal-head { display: flex; justify-content: space-between; align-items: baseline; margin: 2px 0 2px; }
.ns-meal-head b { font-size: 1.0625rem; font-weight: 640; color: var(--ink); }
.ns-meal-head span { font-size: .875rem; color: var(--ink-2); }
.ns-qty { text-align: center; font-weight: 620; font-size: 1.0625rem; line-height: 38px; color: var(--ink); }
/* rows built from widgets (diary items, search results): hairline between rows */
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-row_"]) + [data-testid="stLayoutWrapper"]:has(> [class*="st-key-row_"]) {
  border-top: 1px solid var(--line); padding-top: 10px;
}
[class*="st-key-row_"] [data-testid="stHorizontalBlock"] { align-items: center !important; gap: 6px !important; }
[class*="st-key-row_"] [data-testid="stColumn"] { min-width: 0 !important; }

/* water glass */
.ns-glass { position: relative; display: flex; align-items: center; justify-content: center; }
.ns-glass svg { display: block; overflow: visible; }
.ns-glass .body { fill: var(--sunken); stroke: none; }
.ns-glass .edge { fill: none; stroke: var(--line-2); stroke-width: 2; }
.ns-glass .fill { fill: var(--water); animation: ns-rise .7s cubic-bezier(.25,.8,.25,1) both; transform-box: fill-box; transform-origin: bottom; }

/* habit strip and badges */
.ns-habits { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); border-radius: 18px; overflow: hidden; }
.ns-habits > div { background: var(--surface); padding: 12px 12px 11px; display: flex; flex-direction: column; gap: 1px; min-width: 0; }
.ns-habits .v { font-size: 1.5rem; line-height: 1.05; font-weight: 600; color: var(--ink); }
.ns-habits .k { font-size: .75rem; color: var(--ink-2); line-height: 1.3; }
.ns-habits .v .ns-ico { font-size: 18px; color: var(--turmeric); margin-left: 2px; vertical-align: 2px; }
.ns-badges { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.ns-badge {
  display: flex; flex-direction: column; align-items: center; text-align: center; gap: 4px;
  padding: 14px 6px 12px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line); min-width: 0;
}
.ns-medal {
  width: 46px; height: 46px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
  background: var(--turmeric-tint); color: var(--ink); margin-bottom: 4px; box-shadow: inset 0 0 0 1.5px var(--turmeric);
}
.ns-medal .ns-ico { font-size: 22px; }
.ns-badge b { font-size: .8125rem; font-weight: 620; color: var(--ink); line-height: 1.25; }
.ns-badge small { font-size: .71875rem; color: var(--ink-3); line-height: 1.3; }
.ns-badge.locked { background: transparent; border-style: dashed; }
.ns-badge.locked .ns-medal { background: transparent; color: var(--ink-3); box-shadow: inset 0 0 0 1.5px var(--line-2); }
.ns-badge.locked b { color: var(--ink-2); }

/* consistency calendar */
.ns-heat { display: grid; grid-template-columns: repeat(7, 1fr); gap: 5px; }
.ns-heat .d { font-size: .6875rem; color: var(--ink-3); text-align: center; padding-bottom: 2px; }
.ns-heat .c { aspect-ratio: 1; border-radius: 6px; background: var(--steel); }
.ns-heat .c.blank { background: transparent; }
.ns-heat .c.today { box-shadow: inset 0 0 0 2px var(--ink); }
.ns-legend { display: flex; align-items: center; gap: 6px; font-size: .75rem; color: var(--ink-3); margin-top: 10px; flex-wrap: wrap; }
.ns-legend i { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }

/* macro split as one stacked bar */
.ns-split { display: flex; height: 12px; border-radius: 999px; overflow: hidden; gap: 2px; margin: 6px 0 12px; }
.ns-split i { display: block; height: 100%; }
.ns-split-legend { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.ns-split-legend div { display: flex; flex-direction: column; gap: 1px; }
.ns-split-legend span { font-size: .8125rem; color: var(--ink-2); display: flex; align-items: center; gap: 6px; }
.ns-split-legend span i { width: 8px; height: 8px; border-radius: 2px; }
.ns-split-legend b { font-size: 1.375rem; font-weight: 600; color: var(--ink); }

/* list rows on the More page: label in the button, a second line in italics */
[class*="st-key-more_"] button {
  justify-content: flex-start !important; text-align: left; min-height: 62px !important;
  padding: 10px 14px !important; border-radius: 16px !important;
}
[class*="st-key-more_"] button span[data-has-shortcut] { width: 100%; justify-content: flex-start !important; gap: 14px !important; }
[class*="st-key-more_"] button [data-testid="stIconMaterial"] { font-size: 22px !important; color: var(--leaf) !important; }
[class*="st-key-more_"] button p { font-size: 1rem !important; font-weight: 600 !important; text-align: left; }
[class*="st-key-more_"] button em { display: block; font-style: normal; font-weight: 450; font-size: .8125rem; color: var(--ink-2); margin-top: 1px; }

/* water quick-add: four buttons in one row, so less padding (Bangla labels are longer) */
[class*="st-key-wq_"] button { padding: 0 4px !important; }
[class*="st-key-wq_"] button p { font-size: .875rem !important; white-space: nowrap; }

/* chips: suggestions, quick add, recent searches */
[class*="st-key-chips"] button, [class*="st-key-chip_"] button {
  border-radius: 999px !important; min-height: 38px !important; padding: 0 14px !important;
  background: var(--surface) !important; border: 1px solid var(--line-2) !important; color: var(--ink) !important;
}
[class*="st-key-chips"] button p, [class*="st-key-chip_"] button p { font-size: .875rem !important; font-weight: 540 !important; white-space: nowrap; }
[class*="st-key-chips"] button:hover, [class*="st-key-chip_"] button:hover { border-color: var(--leaf) !important; color: var(--leaf) !important; }
[class*="st-key-chips"] [data-testid="stIconMaterial"] { color: var(--leaf) !important; font-size: 18px !important; }
.st-key-chips_quick, .st-key-chips_recent { padding-bottom: 2px; scrollbar-width: none; }
.st-key-chips_quick::-webkit-scrollbar, .st-key-chips_recent::-webkit-scrollbar { display: none; }

/* step indicator for onboarding */
.ns-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin: 2px 0 6px; }
.ns-steps i { height: 4px; border-radius: 2px; background: var(--steel); }
.ns-steps i.on { background: var(--leaf); }
.ns-step-lbl { font-size: .8125rem; color: var(--ink-2); }

/* compact macro inputs (scan results, custom food) without +/- steppers */
[class*="nostep"] [data-testid="stNumberInputContainer"] button { display: none !important; }
[class*="nostep"] [data-testid="stNumberInputContainer"] input { padding-left: 10px !important; padding-right: 6px !important; }
.ns-conf { font-size: .8125rem; font-weight: 560; }

/* ============================== motion ============================== */
@keyframes ns-draw { from { stroke-dashoffset: var(--len); } to { stroke-dashoffset: 0; } }
@keyframes ns-rise { from { transform: scaleY(0); } to { transform: scaleY(1); } }
@keyframes ns-show { to { opacity: 1; } }
@keyframes ns-run { from { background-position: -40% 0; } to { background-position: 140% 0; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
"""
