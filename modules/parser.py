"""Parses and normalises a diet plan into the weekly structure (FR-08, FR-12)."""
import json
import re

from .nutrition import MEAL_LABELS

SLOT_ORDER = list(MEAL_LABELS)
_SLOT_ALIASES = {
    "breakfast": "breakfast",
    "mid_morning": "mid_morning",
    "mid-morning": "mid_morning",
    "midmorning": "mid_morning",
    "morning_snack": "mid_morning",
    "lunch": "lunch",
    "evening": "evening",
    "evening_snack": "evening",
    "snack": "evening",
    "dinner": "dinner",
}


class PlanParseError(ValueError):
    """Raised when a response cannot be turned into a usable plan."""


def _num(value) -> int:
    try:
        return max(0, round(float(value)))
    except (TypeError, ValueError):
        match = re.search(r"\d+(\.\d+)?", str(value or ""))
        return round(float(match.group())) if match else 0


def _text(value, limit=200) -> str:
    return " ".join(str(value or "").split())[:limit]


def _load(raw):
    if isinstance(raw, dict):
        return raw
    text = (raw or "").strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.MULTILINE).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise PlanParseError("The response did not contain a plan.")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError as exc:
        raise PlanParseError("The response was not valid JSON.") from exc


def parse_diet_response(raw) -> dict:
    """Return {'days': [...], 'tips': [...], 'weekly': {...}, 'warnings': [...]}."""
    data = _load(raw)
    days_in = data.get("days")
    if not isinstance(days_in, list) or not days_in:
        raise PlanParseError("The plan had no days.")

    days = []
    for day in days_in[:7]:
        meals = []
        for meal in day.get("meals") or []:
            slot = _SLOT_ALIASES.get(_text(meal.get("slot"), 30).lower().replace(" ", "_"))
            if not slot:
                continue
            meals.append({
                "slot": slot,
                "label": MEAL_LABELS[slot],
                "name": _text(meal.get("name"), 120) or MEAL_LABELS[slot],
                "items": _text(meal.get("items"), 250),
                "portion": _text(meal.get("portion"), 60),
                "calories": _num(meal.get("calories")),
                "protein_g": _num(meal.get("protein_g")),
                "carbs_g": _num(meal.get("carbs_g")),
                "fat_g": _num(meal.get("fat_g")),
            })
        if not meals:
            continue
        meals.sort(key=lambda m: SLOT_ORDER.index(m["slot"]))
        totals = {k: sum(m[k] for m in meals) for k in ("calories", "protein_g", "carbs_g", "fat_g")}
        days.append({"day": _text(day.get("day"), 20) or f"Day {len(days) + 1}",
                     "meals": meals, "totals": totals})

    if len(days) < 7:
        raise PlanParseError("The plan did not cover all 7 days.")

    weekly = {k: round(sum(d["totals"][k] for d in days) / len(days))
              for k in ("calories", "protein_g", "carbs_g", "fat_g")}
    tips = [_text(t, 200) for t in (data.get("tips") or []) if _text(t)][:5]
    warnings = [_text(w, 200) for w in (data.get("warnings") or []) if _text(w)]

    return {"days": days, "tips": tips, "weekly": weekly, "warnings": warnings}
