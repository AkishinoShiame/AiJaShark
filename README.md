# AiJaShark

Employees spend time working. AI呷啥(AiJaShark) spends time assist food deciding.

AiJaShark is an AI-powered lunch/dinner recommendation agent designed to help
employees spend less time deciding what to eat and more time enjoying
meaningful breaks. By leveraging employee preferences, dining history,
location, available break windows, nutrition goals, weather conditions, and
nearby restaurant data, AiJaShark proactively recommends personalized meal
options tailored to each employee's context — moving directly from "What
should I eat?" to "Let's eat."

## Project structure

- [`aijashark/`](aijashark) — the core Python package
  - `models.py` — domain data classes (employee, restaurant, meal, context)
  - `engine.py` — the `RecommendationEngine` that scores and ranks options
  - `data/` — sample restaurant/menu data used for demos and tests
  - `cli.py` — a command line entry point
- [`docs/knowledge-base/`](docs/knowledge-base) — the domain knowledge behind
  the recommendation logic (decision factors, nutrition and weather
  handling)
- [`.github/copilot-instructions.md`](.github/copilot-instructions.md) —
  instructions for Copilot coding agents working in this repository
- [`tests/`](tests) — unit tests

## Usage

Get a demo recommendation using the bundled sample restaurant data:

```bash
python -m aijashark --name Alice --break-minutes 30 --weather rainy --liked-cuisine thai
```

Or use the library directly:

```python
from aijashark import DecisionContext, Employee, NutritionGoal, RecommendationEngine, Weather
from aijashark.data import sample_restaurants

employee = Employee(
    name="Alice",
    liked_cuisines=["thai"],
    nutrition_goal=NutritionGoal(target_calories=600),
)
context = DecisionContext(break_minutes=30, weather=Weather.MILD)

engine = RecommendationEngine()
for rec in engine.recommend(employee, sample_restaurants(), context):
    print(rec.restaurant.name, rec.meal.name, rec.score, rec.reasons)
```

## Development

Run the test suite with:

```bash
python -m pytest
```
