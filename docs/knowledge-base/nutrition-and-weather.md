# Nutrition guidance

AiJaShark does not attempt to be a medical or clinical nutrition tool. It
uses lightweight heuristics to nudge recommendations towards an employee's
stated goal for a single meal.

## Nutrition goals

An employee sets a `NutritionGoal` with:

- `target_calories` — the ideal calorie count for this meal (e.g. 600 for a
  typical lunch).
- `calorie_tolerance` — how far above/below the target is still considered
  "on target" (e.g. ±150 kcal).
- `dietary_restrictions` — hard constraints such as `vegetarian`, `vegan`,
  `halal`, `gluten-free`, `nut-free`. Meals that don't satisfy an employee's
  restrictions are filtered out entirely, never just down-ranked.

## Scoring

- A meal whose `calories` falls within `target_calories ± calorie_tolerance`
  gets full nutrition score.
- The further outside the tolerance band, the lower the score, down to a
  floor so a single bad-fit meal isn't excluded outright (only hard dietary
  restrictions exclude a meal).
- Meals tagged `healthy` get a small bonus, reflecting the project's goal of
  "encourage healthier eating habits" — this is a soft nudge, not a
  requirement.

## Weather handling

- `sunny` / `mild` weather: no adjustment, walkable restaurants are fine.
- `rainy` / `snowy` / `extreme_heat` / `extreme_cold`: restaurants that
  `supports_delivery` are boosted, and restaurants that require a longer walk
  (`distance_minutes` beyond a short threshold) are penalized, since walking
  in bad weather during a short break reduces well-being rather than
  improving it.

## Break window handling

- The total time budget for a restaurant + meal is approximated as
  `2 * distance_minutes + dine_in_minutes` (round trip walk/drive plus eating
  time), or just `dine_in_minutes` if the restaurant supports delivery to the
  office.
- Any option whose total time exceeds the employee's `break_minutes` is
  filtered out as infeasible.
- Options that leave at least 10 minutes of buffer are scored slightly
  higher than options that use the entire break, since a slower/pressured
  meal undermines the goal of "enjoying meaningful breaks".
