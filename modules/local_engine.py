"""Built-in nutrition engine.

Used when no AI API key is configured, or as a fallback when the AI service
fails (NFR-08). Produces the same JSON-like structure the AI is asked for,
so the parser and templates treat both sources the same way.
"""
import random

from .meal_data import ALLERGY_KEYWORDS, DIET_EXCLUDES, MEALS
from .nutrition import MEAL_SPLIT

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

TIPS = {
    "weight_loss": [
        "Fill half your plate with vegetables at lunch and dinner.",
        "Drink a glass of water before each main meal.",
        "Aim for 7-8 hours of sleep; poor sleep increases hunger.",
    ],
    "weight_gain": [
        "Eat every 3 hours and don't skip snacks.",
        "Add a spoon of ghee, oil or nut butter to meals for extra energy.",
        "Pair your diet with strength training to gain muscle, not just fat.",
    ],
    "muscle_gain": [
        "Spread protein evenly across all meals.",
        "Eat a protein-rich meal within 2 hours after your workout.",
        "Progressively increase training load each week.",
    ],
    "maintenance": [
        "Keep portions consistent and listen to hunger cues.",
        "Include a variety of colourful vegetables and fruits each day.",
        "Stay active with at least 150 minutes of exercise per week.",
    ],
}


def _allergy_filters(allergies: str):
    """Return (tags_to_exclude, free_text_words) from the user's allergy text."""
    tags, words = set(), []
    for raw in (allergies or "").lower().split(","):
        word = raw.strip()
        if not word:
            continue
        words.append(word)
        for tag, keywords in ALLERGY_KEYWORDS.items():
            if any(k in word for k in keywords):
                tags.add(tag)
    return tags, words


def _allowed(meal, excluded_tags, words) -> bool:
    if meal["contains"] & excluded_tags:
        return False
    text = (meal["name"] + " " + meal["items"]).lower()
    return not any(len(w) >= 3 and w in text for w in words)


def _scaled(meal, target_kcal):
    factor = max(0.6, min(1.8, target_kcal / meal["calories"]))
    return {
        "name": meal["name"],
        "items": meal["items"],
        "portion": f"{factor:.1f}x standard serving",
        "calories": round(meal["calories"] * factor),
        "protein_g": round(meal["protein_g"] * factor),
        "carbs_g": round(meal["carbs_g"] * factor),
        "fat_g": round(meal["fat_g"] * factor),
    }


def build_local_plan(user: dict, targets: dict, seed=None) -> dict:
    """Create a 7-day plan from the meal library, scaled to calorie targets."""
    rng = random.Random(seed)
    diet_tags = DIET_EXCLUDES[user["diet_type"]]
    allergy_tags, words = _allergy_filters(user.get("allergies", ""))
    warnings = []

    pools = {}
    for slot in MEAL_SPLIT:
        options = [m for m in MEALS[slot] if _allowed(m, diet_tags | allergy_tags, words)]
        if not options:
            # Allergies ruled everything out: keep the diet rule, drop the allergy rule.
            options = [m for m in MEALS[slot] if not m["contains"] & diet_tags]
            warnings.append(
                f"Few {slot.replace('_', '-')} options avoid all your listed foods; "
                "please check those meals carefully."
            )
        rng.shuffle(options)
        pools[slot] = options

    days = []
    for i, day in enumerate(DAYS):
        meals = []
        for slot, share in MEAL_SPLIT.items():
            options = pools[slot]
            meal = _scaled(options[i % len(options)], targets["calories"] * share)
            meal["slot"] = slot
            meals.append(meal)
        days.append({"day": day, "meals": meals})

    return {"days": days, "tips": TIPS[user["goal"]], "warnings": warnings}
