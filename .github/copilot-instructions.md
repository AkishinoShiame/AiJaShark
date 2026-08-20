# Copilot Instructions for AiJaShark

AiJaShark (AI呷啥) is an AI-powered lunch/dinner recommendation agent. Its goal
is to help employees move from "What should I eat?" to "Let's eat." by
proactively recommending personalized meal options based on each employee's
context.

## Project purpose

Reduce decision fatigue, improve employee well-being, encourage healthier
eating habits, and create a better workplace experience through intelligent,
agent-driven meal recommendations. Recommendations should take into account:

- Employee preferences (cuisines, dietary restrictions, likes/dislikes)
- Dining history (avoid excessive repeats, encourage variety)
- Location (distance/travel time to restaurants)
- Available break window (time budget for the meal)
- Nutrition goals (calories, macros, dietary tags)
- Weather conditions (favor indoor/delivery options in bad weather)
- Nearby restaurant data (menus, ratings, price)

## Repository layout

- `aijashark/` — core Python package
  - `models.py` — domain data classes (`Employee`, `Restaurant`, `MealOption`,
    `DecisionContext`, `Recommendation`)
  - `engine.py` — `RecommendationEngine`, the scoring/ranking logic
  - `data/` — sample restaurant/menu data used for demos and tests
  - `cli.py` — command line entry point (`python -m aijashark`)
- `docs/knowledge-base/` — domain knowledge that documents *why* the engine
  scores things the way it does (nutrition guidance, weather handling,
  decision-fatigue factors). Keep this in sync with `engine.py` scoring logic.
- `tests/` — pytest unit tests for the package

## Conventions

- Target Python 3.10+, use standard library `dataclasses` and `typing` for
  models; avoid adding new third-party dependencies unless strictly
  necessary — this project intentionally has zero runtime dependencies.
- Keep the recommendation engine deterministic and explainable: every
  `Recommendation` should include a human-readable `reasons` list describing
  why it was chosen, not just a numeric score.
- Favor small, composable scoring functions in `engine.py` (one per factor:
  preference, history/variety, nutrition, weather, break window) over one
  large scoring method, so new factors are easy to add and test in isolation.
- Add/extend unit tests under `tests/` for any new scoring factor or model
  change. Tests use `pytest` and should not require network access.

## Running checks locally

```bash
python -m pytest
```

There is no build step; the package is pure Python with no external
dependencies.
