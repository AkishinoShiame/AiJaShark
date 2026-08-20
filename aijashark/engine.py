"""The recommendation engine used to rank meal options for an employee.

See ``docs/knowledge-base/decision-factors.md`` for the rationale behind each
scoring factor implemented here.
"""

from __future__ import annotations

from dataclasses import dataclass

from .models import DecisionContext, Employee, MealOption, Recommendation, Restaurant

#: Minimum walk time (minutes, one-way) considered "short" in harsh weather.
_SHORT_WALK_MINUTES = 5

#: Extra break-time buffer (minutes) that earns a comfort bonus.
_COMFORTABLE_BUFFER_MINUTES = 10


def _total_visit_minutes(restaurant: Restaurant, meal: MealOption) -> int:
    """Approximate total time needed to get the meal and eat it."""

    if restaurant.supports_delivery:
        return meal.dine_in_minutes
    return 2 * restaurant.distance_minutes + meal.dine_in_minutes


def _score_preference(
    employee: Employee, restaurant: Restaurant, meal: MealOption, context: DecisionContext
) -> tuple[float, str | None]:
    if meal.cuisine in employee.disliked_cuisines:
        return -5.0, f"You've said you dislike {meal.cuisine} food"
    if meal.cuisine in employee.liked_cuisines:
        return 3.0, f"Matches your love of {meal.cuisine} food"
    return 0.0, None


def _score_variety(
    employee: Employee, restaurant: Restaurant, meal: MealOption, context: DecisionContext
) -> tuple[float, str | None]:
    if meal.name in employee.recent_meal_names:
        return -3.0, f"You had {meal.name} recently, but variety is good for you"
    if restaurant.id in employee.recent_restaurant_ids:
        return -1.0, f"You visited {restaurant.name} recently"
    return 1.0, f"You haven't had {meal.name} in a while"


def _score_nutrition(
    employee: Employee, restaurant: Restaurant, meal: MealOption, context: DecisionContext
) -> tuple[float, str | None]:
    score = 0.0
    reason = None
    goal = employee.nutrition_goal
    if goal is not None:
        diff = abs(meal.calories - goal.target_calories)
        if diff <= goal.calorie_tolerance:
            score += 2.0
            reason = f"Fits your ~{goal.target_calories} kcal goal"
        else:
            over_by = diff - goal.calorie_tolerance
            score -= min(2.0, over_by / 100)
    if "healthy" in meal.tags:
        score += 1.0
        reason = reason or "Tagged as a healthy option"
    return score, reason


def _score_weather(
    employee: Employee, restaurant: Restaurant, meal: MealOption, context: DecisionContext
) -> tuple[float, str | None]:
    if not context.weather.is_harsh:
        return 0.0, None
    if restaurant.supports_delivery:
        return 2.0, f"Delivers, so no need to go out in the {context.weather.value.replace('_', ' ')}"
    if restaurant.distance_minutes > _SHORT_WALK_MINUTES:
        return -2.0, f"Requires a longer walk in {context.weather.value.replace('_', ' ')} weather"
    return 0.0, None


def _score_break_window(
    employee: Employee, restaurant: Restaurant, meal: MealOption, context: DecisionContext
) -> tuple[float, str | None]:
    total_minutes = _total_visit_minutes(restaurant, meal)
    buffer_minutes = context.break_minutes - total_minutes
    if buffer_minutes >= _COMFORTABLE_BUFFER_MINUTES:
        return 1.0, f"Fits comfortably in your {context.break_minutes}-minute break"
    return 0.0, None


@dataclass(frozen=True)
class _Factor:
    name: str
    weight: float
    scorer: staticmethod


class RecommendationEngine:
    """Ranks restaurant/meal combinations for a given employee and context."""

    FACTORS: tuple[_Factor, ...] = (
        _Factor("preference", 1.0, staticmethod(_score_preference)),
        _Factor("variety", 1.0, staticmethod(_score_variety)),
        _Factor("nutrition", 1.0, staticmethod(_score_nutrition)),
        _Factor("weather", 1.0, staticmethod(_score_weather)),
        _Factor("break_window", 1.0, staticmethod(_score_break_window)),
    )

    def is_feasible(
        self, employee: Employee, restaurant: Restaurant, meal: MealOption, context: DecisionContext
    ) -> bool:
        """Whether a meal option is allowed at all (hard constraints)."""

        if any(restriction not in meal.tags for restriction in employee.dietary_restrictions):
            return False
        if _total_visit_minutes(restaurant, meal) > context.break_minutes:
            return False
        return True

    def score(
        self, employee: Employee, restaurant: Restaurant, meal: MealOption, context: DecisionContext
    ) -> tuple[float, list[str]]:
        """Compute the total score and reasons for a single meal option."""

        total = 0.0
        reasons: list[str] = []
        for factor in self.FACTORS:
            contribution, reason = factor.scorer(employee, restaurant, meal, context)
            total += factor.weight * contribution
            if reason:
                reasons.append(reason)
        return total, reasons

    def recommend(
        self,
        employee: Employee,
        restaurants: list[Restaurant],
        context: DecisionContext,
        top_n: int = 3,
    ) -> list[Recommendation]:
        """Return the top ``top_n`` recommendations for the employee."""

        candidates: list[Recommendation] = []
        for restaurant in restaurants:
            for meal in restaurant.menu:
                if not self.is_feasible(employee, restaurant, meal, context):
                    continue
                total, reasons = self.score(employee, restaurant, meal, context)
                candidates.append(Recommendation(restaurant, meal, total, reasons))

        candidates.sort(key=lambda rec: rec.score, reverse=True)
        return candidates[:top_n]
