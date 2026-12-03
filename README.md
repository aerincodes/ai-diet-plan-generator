# AI Diet Plan Generator

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Flask](https://img.shields.io/badge/Flask-3-black)
![License](https://img.shields.io/badge/license-MIT-green)

**Live demo:** https://ai-diet-plan-generator.onrender.com
*(free hosting – the first load after a while may take ~30 seconds to wake up)*

A Flask web app that builds a personalised 7-day diet plan from your age, gender, weight, height,
activity level, health goal, diet type and allergies.

- **AI mode** – if `OPENAI_API_KEY` is set, the plan is written by an OpenAI model (default `gpt-4o-mini`).
- **Built-in mode** – with no key (or if the AI call fails), a rule-based nutrition engine builds the plan
  instantly, so the app always works.

Daily targets use the Mifflin-St Jeor BMR formula × activity factor, adjusted for the goal
(−500 kcal weight loss, +400 weight gain, +300 muscle gain). Protein is set per kg of body weight,
fat is 25 % of calories and carbs make up the rest.

## Screenshots
| Enter your details | Your targets |
|---|---|
| ![Form](docs/screenshots/1-home-form.png) | ![Summary](docs/screenshots/2-plan-summary.png) |
| **7-day meal plan** | **Works on mobile** |
| ![Meals](docs/screenshots/3-weekly-meals.png) | ![Mobile](docs/screenshots/4-mobile.png) |

## Features
- Input form with validation and clear error messages
- BMI, BMR, TDEE and daily calorie/macro targets
- 7-day plan with 5 meals a day (breakfast, mid-morning, lunch, evening snack, dinner)
- Diet types: non-veg, vegetarian, vegan, gluten-free, dairy-free; allergy filtering
- Regenerate a new plan with one click, history of your last 5 plans
- Print / save as PDF, responsive on phones (360 px and up)
- JSON API: `POST /api/plan`

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then edit .env
python app.py
```
Open http://127.0.0.1:5000

On macOS/Linux use `source .venv/bin/activate` and `cp .env.example .env`.

## Configuration (`.env`)
| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs session cookies. Set a long random value in production. |
| `OPENAI_API_KEY` | Optional. Enables AI-generated plans. |
| `OPENAI_MODEL` | Model name (default `gpt-4o-mini`). |
| `AI_TIMEOUT_SECONDS` | AI request timeout (default 30). |
| `SESSION_COOKIE_SECURE` | Set to `1` when served over HTTPS. |

## Deploy
```bash
gunicorn app:app --bind 0.0.0.0:8000 --workers 2
```
Works on Render, Railway or any Linux host: set the variables above in the host's environment.

## API example
```bash
curl -X POST http://127.0.0.1:5000/api/plan -H "Content-Type: application/json" \
  -d '{"name":"Asha","age":28,"gender":"female","weight_kg":60,"height_cm":162,
       "activity":"light","goal":"weight_loss","diet_type":"vegetarian","allergies":"peanuts"}'
```

## Project structure
```
app.py                 Flask routes
config.py              Settings from environment
modules/
  validator.py         Input cleaning and validation
  nutrition.py         BMI, BMR, TDEE and macro targets
  meal_data.py         Meal database for the built-in engine
  local_engine.py      Rule-based plan builder
  prompt_builder.py    AI prompt
  ai_engine.py         OpenAI call
  parser.py            Validates and normalises plan JSON
  storage.py           SQLite plan history (instance/diet_plans.db)
templates/             Jinja2 pages
static/                CSS and JavaScript
```

> This app gives general guidance only and is not medical advice. Consult a doctor or dietitian
> before making major diet changes.

## Author
**Aryan Harpal** – Python/Flask Developer · [GitHub](https://github.com/aerincodes)

## License
MIT – see [LICENSE](LICENSE).
