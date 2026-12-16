"""
Localization for MacroLens AI — English ⇄ Bangla.

Usage:
    from core.i18n import t
    st.button(t("Add food"))

`t(s)` returns the Bangla string for `s` when the language is set to "bn",
otherwise the original English. Unknown strings fall back to English, so nothing
ever breaks — you just see English until a translation is added to TRANSLATIONS.

The Bangla here is clean, standard Bangladeshi Bengali (প্রমিত বাংলা): polite
"আপনি/আপনার" with natural button phrasing ("যোগ করুন", "সেভ করুন", "দেখুন").

➜ When you add ANY new user-facing string elsewhere, wrap it in t() and add an
  entry here. See the [[bilingual-ui-maintenance]] note.
"""
from __future__ import annotations

import re

from core.i18n_foods import FOOD_NAMES

LANG_KEY = "lang"
LANGS = ("en", "bn")

# Western → Bengali numerals, and inline unit words.
_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
_UNIT_MAP = {"kcal": "ক্যালরি", "kg": "কেজি", "ml": "মিলি", "g": "গ্রাম"}
_UNIT_RE = re.compile(r"(\d[\d.,]*)\s*(kcal|kg|ml|g)\b")

# Serving-unit words (used in food "unit" strings like "1 bowl", "2 pieces").
_WORD_UNITS = {
    "serving": "পরিবেশন", "servings": "পরিবেশন", "bowl": "বাটি", "bowls": "বাটি",
    "plate": "প্লেট", "plates": "প্লেট", "piece": "পিস", "pieces": "পিস",
    "cup": "কাপ", "cups": "কাপ", "glass": "গ্লাস", "glasses": "গ্লাস",
    "slice": "স্লাইস", "slices": "স্লাইস", "medium": "মাঝারি", "large": "বড়",
    "small": "ছোট", "can": "ক্যান", "scoop": "স্কুপ", "scoops": "স্কুপ",
    "tbsp": "টেবিল চামচ", "tsp": "চা চামচ", "roll": "রোল", "bar": "বার",
    "burger": "বার্গার", "egg": "ডিম", "eggs": "ডিম",
    "sandwich": "স্যান্ডউইচ", "wrap": "র‍্যাপ", "gravy": "ঝোল", "cakes": "কেক", "cooked": "রান্না করা",
    "juice": "জুস", "inch": "ইঞ্চি", "hot": "হট", "dog": "ডগ", "links": "পিস", "cookies": "কুকি",
    "waffle": "ওয়াফল",
}
_WORD_RE = re.compile(r"\b(" + "|".join(sorted(_WORD_UNITS, key=len, reverse=True)) + r")\b")


def get_lang() -> str:
    from core import database as db
    return db.get_meta(LANG_KEY, "en") or "en"


def set_lang(lang: str) -> None:
    from core import database as db
    db.set_meta(LANG_KEY, lang if lang in LANGS else "en")


def toggle_lang() -> str:
    new = "bn" if get_lang() == "en" else "en"
    set_lang(new)
    return new


def is_bn() -> bool:
    return get_lang() == "bn"


def num(x) -> str:
    """Western digits → Bengali digits (bn only)."""
    s = str(x)
    return s.translate(_DIGITS) if get_lang() == "bn" else s


def loc(s: str) -> str:
    """Localize a display string's numbers + units to Bangla (bn only).
    Safe for plain text — do NOT pass HTML/CSS (it would convert px/rgba digits)."""
    if not s or get_lang() != "bn":
        return s
    s = _UNIT_RE.sub(lambda m: m.group(1) + " " + _UNIT_MAP[m.group(2)], s)
    s = _WORD_RE.sub(lambda m: _WORD_UNITS[m.group(1).lower()], s)
    return s.translate(_DIGITS)


def unit(u: str) -> str:
    """A bare unit label (kcal, kg, g, ml) in the active language."""
    return _UNIT_MAP.get(u, u) if get_lang() == "bn" else u


def t(s: str) -> str:
    """Translate a UI string or food name for the active language (English fallback)."""
    if not s or get_lang() != "bn":
        return s
    return _ALL.get(s, s)


def tf(en: str, bn: str) -> str:
    """Inline one-off translation; the Bangla side gets Bengali numerals + units."""
    return loc(bn) if get_lang() == "bn" else en


# --------------------------------------------------------------------------- #
#  English  →  Bangla (standard Bangladeshi Bengali)                          #
# --------------------------------------------------------------------------- #
TRANSLATIONS: dict[str, str] = {
    # ---- nav / chrome ----
    "Yesterday": "গতকাল",
    "Calories, macros and streaks over time": "সময়ের সাথে ক্যালরি, ম্যাক্রো ও স্ট্রিক",
    "Log weigh-ins and see when you'll reach your target": "ওজন লিখুন, দেখুন কবে লক্ষ্যে পৌঁছাবেন",
    "Today's glasses and the last 7 days": "আজকের গ্লাস ও শেষ ৭ দিন",
    "Your level, streaks and badges": "আপনার লেভেল, স্ট্রিক ও ব্যাজ",
    "Profile, targets, appearance, AI and your data": "প্রোফাইল, লক্ষ্য, চেহারা, এআই ও আপনার ডেটা",
    "Diary": "ডায়েরি",
    "Scan": "স্ক্যান",
    "Coach": "কোচ",
    "More": "আরও",
    "Analytics": "অ্যানালিটিক্স",
    "Weight": "ওজন",
    "Achievements": "অর্জন",
    "Settings": "সেটিংস",

    # ---- common buttons / words ----
    "Back": "পেছনে",
    "Continue": "এগিয়ে যান",
    "Total": "মোট",
    "Calories": "ক্যালরি",
    "P": "প্রো",
    "C": "কার্ব",
    "F": "ফ্যাট",
    "Add food": "খাবার যোগ করুন",
    "Scan a meal": "খাবার স্ক্যান করুন",
    "Add": "যোগ করুন",
    "Discard": "বাতিল করুন",
    "Goal": "লক্ষ্য",
    "Food": "খাবার",
    "Current": "বর্তমান",
    "Start": "শুরু",
    "Change": "পরিবর্তন",
    "Target": "লক্ষ্য",
    "kcal": "ক্যালরি",
    "glasses": "গ্লাস",
    "protein": "প্রোটিন",
    "carbs": "কার্বস",
    "fat": "ফ্যাট",
    "fiber": "ফাইবার",
    "Protein": "প্রোটিন",
    "Carbs": "কার্বস",
    "Fat": "ফ্যাট",
    "Fiber": "ফাইবার",
    "Macros": "ম্যাক্রো",
    "Water": "পানি",

    # ---- greetings ----
    "Good morning": "শুভ সকাল",
    "Good afternoon": "শুভ দুপুর",
    "Good evening": "শুভ সন্ধ্যা",

    # ---- dashboard ----
    "Nothing logged yet today. Scan or add a meal to see it here.": "আজ এখনও কিছু লেখা হয়নি। এখানে দেখতে একটি খাবার স্ক্যান বা যোগ করুন।",
    "Open the diary": "ডায়েরি খুলুন",
    "Log weight": "ওজন লিখুন",
    "No weight logged yet": "এখনও কোনো ওজন লেখা হয়নি",
    "Target reached": "লক্ষ্যে পৌঁছেছেন",

    # ---- diary ----
    "Search": "খুঁজুন",
    "Favorites": "পছন্দের",
    "Recent": "সাম্প্রতিক",
    "Saved meals": "খাবার সেট",
    "Custom": "নিজের খাবার",
    "Add a food that isn't in the list. You can attach a photo and keep it in My foods to use again.": "তালিকায় নেই এমন খাবার যোগ করুন। চাইলে ছবি দিয়ে আমার খাবার-এ রেখে পরে আবার ব্যবহার করতে পারেন।",
    "Serving": "পরিবেশন",
    "Per serving. Macros in grams.": "প্রতি পরিবেশন। ম্যাক্রো গ্রামে।",
    "Keep in My foods to use again": "আবার ব্যবহারের জন্য আমার খাবার-এ রাখুন",
    "Today": "আজ",
    "Nothing logged yet.": "এখনও কিছু লেখা হয়নি।",
    "All": "সব",
    "Bangladeshi": "বাংলাদেশি",
    "Fruit": "ফল",
    "Drinks": "পানীয়",
    "Sweets": "মিষ্টি",
    "Fast food": "ফাস্ট ফুড",
    "Everyday": "প্রতিদিনের",
    "Meal": "খাবারের বেলা",
    "Breakfast": "সকালের নাশতা",
    "Lunch": "দুপুরের খাবার",
    "Dinner": "রাতের খাবার",
    "Snacks": "হালকা নাশতা",
    "Sehri": "সেহরি",
    "Iftar": "ইফতার",
    "Cuisine": "রান্নার ধরন",
    "Search foods": "খাবার খুঁজুন",
    "Your most-logged foods will appear here.": "আপনার বেশি লেখা খাবারগুলো এখানে আসবে।",
    "Recently logged foods will appear here.": "সাম্প্রতিক লেখা খাবারগুলো এখানে আসবে।",
    "Food name": "খাবারের নাম",
    "Emoji": "ইমোজি",
    "Qty": "সংখ্যা",
    "Photo (optional)": "ছবি (ঐচ্ছিক)",
    "Add to diary": "ডায়েরিতে যোগ করুন",
    "My Foods": "আমার খাবার",

    # ---- scan ----
    "Take or upload a photo of your plate, check what it finds, then save it to your diary.": "প্লেটের ছবি তুলুন বা আপলোড করুন, যা পাওয়া গেল দেখে নিন, তারপর ডায়েরিতে সেভ করুন।",
    "Offline estimate": "অফলাইন অনুমান",
    "Without an AI key the app guesses from the photo's colours. Add an Ollama key in Settings to recognise the actual foods.": "এআই কী ছাড়া অ্যাপটি ছবির রং দেখে অনুমান করে। আসল খাবার চিনতে সেটিংসে একটি Ollama কী দিন।",
    "Camera": "ক্যামেরা",
    "Upload": "আপলোড",
    "Analyze photo": "ছবি বিশ্লেষণ করুন",
    "No foods found. Try a closer, brighter photo.": "কোনো খাবার পাওয়া যায়নি। আরও কাছ থেকে, আলোতে ছবি তুলুন।",
    "Found in your photo": "আপনার ছবিতে যা পাওয়া গেছে",
    "Adjust any number before saving. Macros are in grams.": "সেভ করার আগে যেকোনো সংখ্যা ঠিক করে নিন। ম্যাক্রো গ্রামে।",
    "Save to diary": "ডায়েরিতে সেভ করুন",
    "Add to meal": "খাবারের বেলায় যোগ করুন",
    "Include": "রাখুন",

    # ---- coach ----
    "Advice based on what you have logged today.": "আজ যা লিখেছেন তার ভিত্তিতে পরামর্শ।",
    "Offline answers": "অফলাইন উত্তর",
    "Connected": "যুক্ত আছে",
    "Try asking": "জিজ্ঞেস করে দেখুন",
    "Ask your coach…": "কোচকে জিজ্ঞেস করুন…",
    "What should I eat for dinner?": "রাতে কী খাবো?",
    "How am I doing today?": "আজ আমি কেমন করছি?",
    "Give me a high-protein snack": "একটা বেশি-প্রোটিনের নাশতা বলুন",
    "Am I drinking enough water?": "আমি কি যথেষ্ট পানি খাচ্ছি?",

    # ---- weight ----
    "Weigh in a few times a week. The trend matters more than any single day.": "সপ্তাহে কয়েকবার ওজন নিন। একদিনের চেয়ে ট্রেন্ডটাই বেশি জরুরি।",
    "Log your first weight to start the trend.": "ট্রেন্ড শুরু করতে প্রথম ওজনটি লিখুন।",
    "Each weigh-in against your target": "লক্ষ্যের সাথে প্রতিটি ওজন",
    "Progress to your target": "লক্ষ্যের দিকে অগ্রগতি",
    "One for every kilogram since your first weigh-in": "প্রথম ওজনের পর থেকে প্রতি কেজির জন্য একটি",
    "Weight (kg)": "ওজন (কেজি)",
    "Date": "তারিখ",
    "Weight over time": "সময়ের সাথে ওজন",
    "Milestones": "মাইলফলক",

    # ---- water ----
    "Tap a glass size each time you drink.": "প্রতিবার পানি পান করলে গ্লাসের মাপটি ট্যাপ করুন।",
    "You've reached today's water goal.": "আজকের পানির লক্ষ্য পূরণ হয়েছে।",
    "Add a glass": "এক গ্লাস যোগ করুন",
    "Other amount": "অন্য পরিমাণ",
    "Reset today": "আজকেরটা রিসেট করুন",
    "Last 7 days": "শেষ ৭ দিন",

    # ---- analytics ----
    "How your days add up over a week or a month.": "সপ্তাহ বা মাস জুড়ে আপনার দিনগুলোর হিসাব।",
    "Where your calories come from": "ক্যালরি কোথা থেকে আসছে",
    "7 days": "৭ দিন",
    "30 days": "৩০ দিন",
    "Days logged": "যেদিন লিখেছেন",
    "Best streak": "সেরা স্ট্রিক",
    "Share of calories from each macro": "প্রতিটি ম্যাক্রো থেকে ক্যালরির ভাগ",
    "Log some meals to see your macro breakdown.":
        "ম্যাক্রোর হিসাব দেখতে কিছু খাবার লিখুন।",

    # ---- achievements ----
    "Badges and levels for logging steadily.": "নিয়মিত লেখার জন্য ব্যাজ ও লেভেল।",
    "Badges": "ব্যাজ",
    "Current streak": "বর্তমান স্ট্রিক",
    "Consistency": "ধারাবাহিকতা",

    # ---- settings ----
    "Profile and goal": "প্রোফাইল ও লক্ষ্য",
    "Recalculate calorie and macro targets": "ক্যালরি ও ম্যাক্রো লক্ষ্য নতুন করে হিসাব করুন",
    "Pace": "গতি",
    "Daily targets": "প্রতিদিনের লক্ষ্য",
    "Set your own numbers here. Saving the profile with “Recalculate” turned on replaces them.": "এখানে নিজের সংখ্যা দিন। “নতুন করে হিসাব” চালু রেখে প্রোফাইল সেভ করলে এগুলো বদলে যাবে।",
    "Appearance": "চেহারা",
    "Light": "লাইট",
    "Dark": "ডার্ক",
    "Normal": "স্বাভাবিক",
    "Large": "বড়",
    "Larger": "আরও বড়",
    "AI model": "এআই মডেল",
    "My foods": "আমার খাবার",
    "Data and privacy": "ডেটা ও গোপনীয়তা",
    "Delete data": "ডেটা মুছুন",
    "Privacy policy and terms": "গোপনীয়তা নীতি ও শর্তাবলি",
    "Name": "নাম",
    "Sex": "লিঙ্গ",
    "Male": "পুরুষ",
    "Female": "নারী",
    "Age": "বয়স",
    "Height (cm)": "উচ্চতা (সেমি)",
    "Activity": "কর্মক্ষমতা",
    "Save profile": "প্রোফাইল সেভ করুন",
    "Save targets": "লক্ষ্য সেভ করুন",
    "Theme": "থিম",
    "Host": "হোস্ট",
    "API key": "এপিআই কী",
    "Save AI settings": "এআই সেটিংস সেভ করুন",
    "Test connection": "সংযোগ পরীক্ষা করুন",
    "I understand this cannot be undone": "আমি বুঝেছি এটি আর ফেরানো যাবে না",
    "Clear all logs": "সব লগ মুছুন",
    "Reset everything": "সবকিছু রিসেট করুন",

    # ---- onboarding ----
    "Count what is on your plate.": "আপনার প্লেটে কী আছে, হিসাব রাখুন।",
    "MacroLens AI tracks calories, macros, water and weight. Snap a photo of a meal or search more than 200 foods, from bhat and dal to burgers.": "MacroLens AI ক্যালরি, ম্যাক্রো, পানি ও ওজনের হিসাব রাখে। খাবারের ছবি তুলুন, অথবা ভাত-ডাল থেকে বার্গার পর্যন্ত ২০০-র বেশি খাবার থেকে খুঁজে নিন।",
    "Get started": "শুরু করুন",
    "Used to work out how many calories your body needs.": "আপনার শরীরের কত ক্যালরি লাগে, তা হিসাব করতে।",
    "Pick a goal and how active you usually are.": "একটি লক্ষ্য বাছুন, আর আপনি সাধারণত কতটা সক্রিয় তা জানান।",
    "See my plan": "আমার প্ল্যান দেখুন",
    "Your plan": "আপনার প্ল্যান",
    "Worked out from your body and goal. You can change it any time in Settings.": "আপনার শরীর ও লক্ষ্য থেকে হিসাব করা। সেটিংসে যেকোনো সময় বদলাতে পারবেন।",
    "Start tracking": "হিসাব শুরু করুন",
    "Weekly pace": "সাপ্তাহিক গতি",
    "About you": "আপনার সম্পর্কে",
    "Your goal": "আপনার লক্ষ্য",
    "Activity level": "কর্মক্ষমতার মাত্রা",
    "Target weight (kg)": "লক্ষ্য ওজন (কেজি)",

    # ---- gamification: levels ----
    "Sprout": "চারা",
    "Rookie": "নবিশ",
    "Tracker": "ট্র্যাকার",
    "Achiever": "অর্জনকারী",
    "Pro": "প্রো",
    "Elite": "এলিট",
    "Legend": "কিংবদন্তি",

    # ---- gamification: badges (name + description) ----
    "First Bite": "প্রথম কামড়",
    "Log your first food": "আপনার প্রথম খাবার লিখুন",
    "AI Vision": "এআই দৃষ্টি",
    "Scan a meal with the camera": "ক্যামেরা দিয়ে খাবার স্ক্যান করুন",
    "On the Scale": "দাঁড়িপাল্লায়",
    "Log your weight": "আপনার ওজন লিখুন",
    "Hydrated": "পানিতে পূর্ণ",
    "Hit your daily water goal": "প্রতিদিনের পানির লক্ষ্য পূরণ করুন",
    "On Target": "লক্ষ্যে",
    "Land within 100 kcal of your goal": "লক্ষ্যের ১০০ ক্যালরির মধ্যে থাকুন",
    "Protein Pro": "প্রোটিন প্রো",
    "Reach your daily protein goal": "প্রতিদিনের প্রোটিন লক্ষ্য পূরণ করুন",
    "Warming Up": "শুরু হচ্ছে",
    "3-day logging streak": "৩ দিনের স্ট্রিক",
    "Week Warrior": "সপ্তাহ যোদ্ধা",
    "7-day logging streak": "৭ দিনের স্ট্রিক",
    "Unstoppable": "অপ্রতিরোধ্য",
    "30-day logging streak": "৩০ দিনের স্ট্রিক",
    "Balanced Day": "ভারসাম্যের দিন",
    "Hit all 3 macro goals in a day": "এক দিনে ৩টি ম্যাক্রো লক্ষ্যই পূরণ করুন",
    "Explorer": "অভিযাত্রী",
    "Log 20 different foods": "২০টি ভিন্ন খাবার লিখুন",
    "Centurion": "শতবীর",
    "Log 100 foods total": "মোট ১০০টি খাবার লিখুন",

    # ---- goals (display only — code keeps the English keys) ----
    "Lose weight": "ওজন কমানো",
    "Maintain": "ধরে রাখা",
    "Gain weight": "ওজন বাড়ানো",
    "Build muscle": "পেশি গঠন",

    # ---- activity levels (display only) ----
    "Sedentary": "নিষ্ক্রিয়",
    "Lightly active": "হালকা সক্রিয়",
    "Moderately active": "মাঝারি সক্রিয়",
    "Very active": "খুব সক্রিয়",
    "Athlete": "ক্রীড়াবিদ",
    "Little or no exercise": "অল্প বা কোনো ব্যায়াম নয়",
    "Light exercise 1–3 days/wk": "হালকা ব্যায়াম, সপ্তাহে ১–৩ দিন",
    "Moderate exercise 3–5 days/wk": "মাঝারি ব্যায়াম, সপ্তাহে ৩–৫ দিন",
    "Hard exercise 6–7 days/wk": "কঠিন ব্যায়াম, সপ্তাহে ৬–৭ দিন",
    "Training twice a day": "দিনে দুইবার অনুশীলন",
}

# Combined lookup: UI strings take priority, then food names.
_ALL: dict[str, str] = {**FOOD_NAMES, **TRANSLATIONS}
