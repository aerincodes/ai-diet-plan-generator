"""Input validation and sanitisation (FR-05, NFR-10)."""
import re

VALID_GENDERS = {"male": "Male", "female": "Female", "other": "Other"}
VALID_ACTIVITIES = {
    "sedentary": "Sedentary (little or no exercise)",
    "light": "Light (1-3 days/week)",
    "moderate": "Moderate (3-5 days/week)",
    "active": "Active (6-7 days/week)",
    "very_active": "Very active (twice a day / physical job)",
}
VALID_GOALS = {
    "weight_loss": "Weight Loss",
    "weight_gain": "Weight Gain",
    "muscle_gain": "Muscle Building",
    "maintenance": "Maintenance",
}
VALID_DIETS = {
    "non_veg": "Non-Vegetarian",
    "vegetarian": "Vegetarian",
    "vegan": "Vegan",
    "gluten_free": "Gluten-Free",
    "dairy_free": "Dairy-Free",
}

_NAME_RE = re.compile(r"[^A-Za-zÀ-ɏऀ-ॿ .'-]")
_ALLERGY_RE = re.compile(r"[^A-Za-zÀ-ɏऀ-ॿ ,\-]")


def sanitise(raw: dict) -> dict:
    """Trim, length-limit and strip unexpected characters from form data."""
    name = _NAME_RE.sub("", (raw.get("name") or "").strip())[:60]
    allergies = _ALLERGY_RE.sub("", (raw.get("allergies") or "").strip())[:200]
    return {
        "name": " ".join(name.split()),
        "age": (raw.get("age") or "").strip()[:4],
        "gender": (raw.get("gender") or "").strip().lower()[:10],
        "weight_kg": (raw.get("weight_kg") or "").strip()[:6],
        "height_cm": (raw.get("height_cm") or "").strip()[:6],
        "activity": (raw.get("activity") or "").strip().lower()[:15],
        "goal": (raw.get("goal") or "").strip().lower()[:15],
        "diet_type": (raw.get("diet_type") or "").strip().lower()[:15],
        "allergies": ", ".join(p.strip() for p in allergies.split(",") if p.strip()),
    }


def validate_user_input(data: dict) -> list:
    """Return a list of plain-language error messages; empty means valid."""
    errors = []

    if not data.get("name"):
        errors.append("Please enter your name.")

    try:
        age = int(data.get("age", ""))
        if not 5 <= age <= 120:
            errors.append("Age must be between 5 and 120 years.")
    except (ValueError, TypeError):
        errors.append("Please enter your age as a whole number.")

    try:
        weight = float(data.get("weight_kg", ""))
        if not 20 <= weight <= 300:
            errors.append("Weight must be between 20 kg and 300 kg.")
    except (ValueError, TypeError):
        errors.append("Please enter your weight in kg.")

    try:
        height = float(data.get("height_cm", ""))
        if not 100 <= height <= 250:
            errors.append("Height must be between 100 cm and 250 cm.")
    except (ValueError, TypeError):
        errors.append("Please enter your height in cm.")

    if data.get("gender") not in VALID_GENDERS:
        errors.append("Please choose a gender option.")
    if data.get("activity") not in VALID_ACTIVITIES:
        errors.append("Please choose how active you are.")
    if data.get("goal") not in VALID_GOALS:
        errors.append("Please choose a health goal.")
    if data.get("diet_type") not in VALID_DIETS:
        errors.append("Please choose a diet type.")

    return errors
