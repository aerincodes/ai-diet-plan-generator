"""Nutrition maths: BMI, BMR (Mifflin-St Jeor), TDEE and daily targets (FR-09)."""

ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}

# Calorie adjustment applied to TDEE for each goal.
GOAL_ADJUSTMENT = {
    "weight_loss": -500,
    "weight_gain": 400,
    "muscle_gain": 300,
    "maintenance": 0,
}

# Protein in grams per kg of body weight for each goal.
PROTEIN_PER_KG = {
    "weight_loss": 1.6,
    "weight_gain": 1.5,
    "muscle_gain": 2.0,
    "maintenance": 1.2,
}

# Share of daily calories for each meal slot (sums to 1.0).
MEAL_SPLIT = {
    "breakfast": 0.25,
    "mid_morning": 0.10,
    "lunch": 0.30,
    "evening": 0.10,
    "dinner": 0.25,
}

MEAL_LABELS = {
    "breakfast": "Breakfast",
    "mid_morning": "Mid-Morning Snack",
    "lunch": "Lunch",
    "evening": "Evening Snack",
    "dinner": "Dinner",
}


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Healthy weight"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    if gender == "male":
        return base + 5
    if gender == "female":
        return base - 161
    return base - 78  # midpoint for "other / prefer not to say"


def daily_targets(user: dict) -> dict:
    """Compute BMI, BMR, TDEE and the calorie / macro targets for the plan."""
    weight = float(user["weight_kg"])
    height = float(user["height_cm"])
    age = int(user["age"])

    bmi = calculate_bmi(weight, height)
    bmr = calculate_bmr(weight, height, age, user["gender"])
    tdee = bmr * ACTIVITY_FACTORS[user["activity"]]

    floor = 1500 if user["gender"] == "male" else 1200
    calories = max(floor, round(tdee + GOAL_ADJUSTMENT[user["goal"]]))

    protein = round(weight * PROTEIN_PER_KG[user["goal"]])
    fat = round(calories * 0.25 / 9)
    carbs = max(0, round((calories - protein * 4 - fat * 9) / 4))

    return {
        "bmi": bmi,
        "bmi_category": bmi_category(bmi),
        "bmr": round(bmr),
        "tdee": round(tdee),
        "calories": calories,
        "protein_g": protein,
        "carbs_g": carbs,
        "fat_g": fat,
    }
