"""Builds the structured prompt sent to the AI API (FR-06)."""
from .validator import VALID_ACTIVITIES, VALID_DIETS, VALID_GOALS

JSON_SHAPE = """{
  "days": [
    {
      "day": "Monday",
      "meals": [
        {"slot": "breakfast", "name": "...", "items": "...", "portion": "...",
         "calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0}
      ]
    }
  ],
  "tips": ["..."]
}"""


def build_prompt(user: dict, targets: dict) -> str:
    """Return the user prompt for the AI, including targets and output format."""
    allergies = (
        f"The person is allergic to or wants to avoid: {user['allergies']}. "
        "Never include these foods."
        if user.get("allergies")
        else "No specific allergies or exclusions."
    )

    return f"""Create a practical 7-day personalised diet plan for this person:

- Name: {user['name']}
- Age: {user['age']} years
- Gender: {user['gender']}
- Weight: {user['weight_kg']} kg
- Height: {user['height_cm']} cm
- BMI: {targets['bmi']} ({targets['bmi_category']})
- Activity level: {VALID_ACTIVITIES[user['activity']]}
- Health goal: {VALID_GOALS[user['goal']]}
- Diet type: {VALID_DIETS[user['diet_type']]}
- {allergies}

Daily targets (already calculated): about {targets['calories']} kcal,
{targets['protein_g']} g protein, {targets['carbs_g']} g carbohydrates, {targets['fat_g']} g fat.

For each day from Monday to Sunday give exactly five meals with these slot values:
breakfast, mid_morning, lunch, evening, dinner.
Each meal needs a short name, the main items, a portion description, and estimated
calories, protein_g, carbs_g and fat_g as whole numbers. Vary meals across the week,
prefer simple, affordable, culturally inclusive foods (Indian home food is welcome),
and keep each day close to the calorie target. Add 3 short practical tips.

Reply with JSON only, in exactly this shape:
{JSON_SHAPE}"""
