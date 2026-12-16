# MacroLens AI

A calorie and nutrition tracker for your phone, in English and Bangla. Log meals from a
photo or from a list of more than 200 foods, most of them Bangladeshi, and keep track of
macros, water and weight. Everything is stored in one SQLite file. There are no accounts.

Built with Python and Streamlit, and deployable to Streamlit Community Cloud from GitHub.

By [Brajesh Kumar](https://github.com/brajesh31-dev) · [Source](https://github.com/brajesh31-dev/macrolens-ai)

## Contents

- [Features](#features)
- [Getting started](#getting-started)
- [Photo recognition and the coach](#photo-recognition-and-the-coach)
- [Design](#design)
- [Project structure](#project-structure)
- [Privacy and disclaimer](#privacy-and-disclaimer)
- [Credits](#credits)

## Features

| Screen | What it does |
|---|---|
| **Today** | Calories left for the day, drawn as a plate whose rim fills meal by meal. Macro bars, quick add for the foods you log most, a water glass, your weight trend, streak and level, and a shareable image of the day. |
| **Diary** | Breakfast, lunch, dinner and snacks for any day. Add food from live search (with a cuisine filter and recent searches), favorites, recent foods, saved meals, or your own custom food with a photo. Change quantities with − and +, or open a food to pick a portion. |
| **Scan** | Take or upload a photo. The foods it finds come back with calories, protein, carbs, fat, fiber and a confidence score, and you can edit every number before saving. |
| **Coach** | Ask about meals, protein, water or how the day is going. Answers use your logged numbers and suggest foods that are easy to find in Bangladesh. |
| **Analytics** | Calories against your goal over 7 or 30 days, where your calories come from, protein per day, and a five-week consistency calendar. |
| **Weight** | Log weigh-ins, follow the trend against your target, and see when you would reach it at your chosen pace. |
| **Water** | One tap per glass (150, 250, 500 or 750 ml) or any other amount, with the last 7 days. |
| **Achievements** | 12 badges, levels, streaks and a consistency score. |
| **Settings** | Profile and goal, your own daily targets, light or dark theme, text size, Ramadan mode, the AI connection, your custom foods, JSON export, and clearing or resetting your data. |

- **Setup** takes four steps and works out your calorie and macro targets with the
  Mifflin–St Jeor equation.
- **English and Bangla:** one tap switches the whole app, including food names, Bengali
  digits (১,২৪০) and units (ক্যালরি, কেজি, মিলি, গ্রাম).
- **Ramadan mode** groups meals as Sehri, Iftar, Dinner and Snacks.
- **The food list** has 202 foods: Bangladeshi dishes, fruit, drinks, sweets, fast food and
  everyday staples, most with a photo.

## Getting started

You need Python 3.11 or newer.

```bash
git clone https://github.com/brajesh31-dev/macrolens-ai.git
cd macrolens-ai

python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py        # or: python -m streamlit run app.py
```

Open http://localhost:8501. The layout is made for phones, so a narrow window or your
browser's device toolbar shows it best.

## Streamlit Community Cloud

1. Sign in at [share.streamlit.io](https://share.streamlit.io/) and create an app from GitHub.
2. Choose `brajesh31-dev/macrolens-ai`, branch `main`, main file `app.py`.
3. In Advanced settings choose Python 3.11. Leave Secrets empty for offline estimates
   and coaching. For live scans and coaching, paste the TOML below with your own key.
4. Deploy and restrict access to trusted users before entering personal data.

```toml
OLLAMA_API_KEY = "replace-with-your-key"
```

A server key locks the AI connection to server settings. Optional overrides are
listed below. Locally, use the ignored `.streamlit/secrets.toml` or Settings.

**Shared storage** — All visitors can view, change, export or delete the same data.
Cloud storage can reset on restart or redeployment. Use sample data for public demos,
leave the key unset to avoid shared usage, and never enter private keys in a shared UI.
For an existing local installation, stop the app and back up the SQLite file before
renaming it to `data/macrolens-ai.db`.


Static file serving is already turned on in `.streamlit/config.toml`, so the bundled
fonts and icon load without extra setup.

## Photo recognition and the coach

MacroLens AI talks to an [Ollama](https://ollama.com) model, either Ollama Cloud or your own
server.

- **With an API key**, photos are recognised by a vision model and the coach can answer
  any question.
- **Without a key** (the default), photo scans are a rough estimate from the photo's
  colours and the coach answers from your logged numbers. Everything else works the same.

Add the key in **Settings → AI model**, where it is kept in the local database. For a
hosted deploy, set it as a Streamlit secret or environment variable instead:

| Name | Default |
|---|---|
| `OLLAMA_API_KEY` | none |
| `OLLAMA_HOST` | `https://ollama.com` |
| `OLLAMA_VISION_MODEL` | `gemma4:31b-cloud` |
| `OLLAMA_CHAT_MODEL` | `gemma4:31b-cloud` |

## Design

- **The plate.** Today's calories are drawn as a thali seen from above: the rim fills meal
  by meal, from breakfast to snacks, and the middle shows what is left.
- **One typeface for both languages.** [Anek Bangla](https://github.com/EkType/Anek) covers
  English and Bangla. Its width axis gives the condensed figures used for every number. The
  fonts are served from `static/fonts`, so they render the same offline and no request goes
  to a font service.
- **Colour.** Banana-leaf green is used for progress and actions, turmeric for the scan
  button and streaks, and cool steel greys for surfaces. The dark theme is a deep leaf green
  rather than black.
- **Where it lives.** The colour tokens and the full stylesheet, including the dark theme
  for Streamlit's own widgets, are in `core/theme.py`. The plate, glass, charts and other
  building blocks are in `core/components.py`.

## Project structure

```
macrolens-ai/
├── app.py                  # router, top bar, bottom navigation, onboarding gate
├── requirements.txt
├── .streamlit/config.toml  # base theme, bundled fonts, static file serving
├── static/
│   ├── fonts/              # Anek Bangla (woff2) and its licence
│   └── icon.png            # app icon
├── core/
│   ├── theme.py            # colour tokens and the stylesheet (light and dark)
│   ├── components.py       # plate, water glass, macro bars, figures, charts, share image
│   ├── database.py         # SQLite storage (all reads and writes)
│   ├── nutrition.py        # BMR/TDEE, goals, macros, food search
│   ├── foods_bd.py, foods_*.py   # generated food catalog with photo links
│   ├── i18n.py             # English ⇄ Bangla (t / tf / loc / num)
│   ├── i18n_foods.py       # Bangla food names
│   ├── ai.py               # Ollama vision and chat, with the offline fallback
│   ├── gamification.py     # streaks, badges, levels and XP
│   └── state.py            # session helpers and the daily summary
└── views/
    ├── onboarding.py  dashboard.py  diary.py  scan.py  coach.py
    └── analytics.py  weight.py  water.py  achievements.py  settings.py
```

- **Local-first:** every read and write goes through `core/database.py` to one SQLite file
  in `data/`.
- **Views are stateless:** each `render()` rebuilds its screen from the database.
- **One network boundary:** `core/ai.py` is the only module that talks to a server.

To change the food catalog, edit the `CATALOG` list in `_build_bd.py` and run
`python _build_bd.py`. It fetches Wikimedia thumbnails into `core/foods_bd.py`. Photos are
loaded from Wikimedia when shown; a food without one shows its emoji instead.

## Privacy and disclaimer

The app stores records on the Streamlit host. Live AI requests may include photos,
messages and nutrition context.

MacroLens AI gives estimates for general wellness. It is not medical advice. Photo estimates
in particular are approximate, so check the numbers that matter, and talk to a
professional before making big changes to your diet.

## Credits

- **Typeface:** [Anek Bangla](https://github.com/EkType/Anek) by Ek Type, under the SIL
  Open Font License (`static/fonts/OFL.txt`).
- **Food photos:** [Wikimedia Commons](https://commons.wikimedia.org/), under the licence
  shown on each file's page.
- **Icons:** Material Symbols, as bundled with Streamlit.
- **Libraries:** [Streamlit](https://streamlit.io), [Plotly](https://plotly.com/python/)
  and [Pillow](https://python-pillow.org).

Free to use and adapt (MIT-style).
