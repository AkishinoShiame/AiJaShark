# Decision factors

AiJaShark ranks meal options for an employee by combining several factors
into a single score. Each factor is implemented as its own function in
`aijashark/engine.py` so it can be reasoned about (and tested) independently.

| Factor | What it captures | Source data |
| --- | --- | --- |
| Preference fit | How well a meal's cuisine/tags match the employee's liked cuisines, and whether it violates a dietary restriction | `Employee.liked_cuisines`, `Employee.dietary_restrictions`, `MealOption.cuisine`, `MealOption.tags` |
| Variety / dining history | Penalizes meals or restaurants the employee ate recently, to avoid decision fatigue turning into food fatigue | `Employee.recent_restaurant_ids`, `Employee.recent_meal_names` |
| Nutrition fit | Rewards meals whose calories/macros are close to the employee's per-meal nutrition goal | `Employee.nutrition_goal`, `MealOption.calories` |
| Weather fit | Favors delivery/indoor-friendly restaurants when the weather is bad (rain, extreme heat/cold) and favors walkable options in good weather | `DecisionContext.weather`, `Restaurant.supports_delivery`, `Restaurant.distance_minutes` |
| Break window fit | Filters out restaurants whose typical visit time (travel + dine time) doesn't fit inside the employee's available break, and rewards options that leave a comfortable buffer | `DecisionContext.break_minutes`, `Restaurant.distance_minutes`, `MealOption.dine_in_minutes` |

## Combining factors

`RecommendationEngine.recommend()`:

1. Filters out any `MealOption` that is infeasible (violates a hard dietary
   restriction, or cannot fit within the break window even with delivery).
2. Scores each remaining option by summing the weighted factor scores.
3. Sorts by score (descending) and returns the top-N `Recommendation`
   objects, each carrying a `reasons` list explaining the score so the
   result stays transparent to the employee ("Matches your love of Thai
   food", "You haven't had this in 2 weeks", "Fits comfortably in your
   30-minute break").

## Adding a new factor

1. Add a small pure function `_score_<factor>(employee, restaurant, meal,
   context) -> tuple[float, str | None]` returning a score contribution and
   an optional human-readable reason.
2. Register it (with a weight) in `RecommendationEngine.FACTORS`.
3. Document the new factor in the table above.
4. Add unit tests in `tests/test_engine.py` covering the new factor in
   isolation.
