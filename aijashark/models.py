"""Domain models for AiJaShark's lunch/dinner recommendation engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Weather(str, Enum):
    """Simplified weather conditions that influence recommendations."""

    SUNNY = "sunny"
    MILD = "mild"
    RAINY = "rainy"
    SNOWY = "snowy"
    EXTREME_HEAT = "extreme_heat"
    EXTREME_COLD = "extreme_cold"

    @property
    def is_harsh(self) -> bool:
        """Whether this weather discourages walking to a restaurant."""

        return self in {
            Weather.RAINY,
            Weather.SNOWY,
            Weather.EXTREME_HEAT,
            Weather.EXTREME_COLD,
        }


@dataclass
class NutritionGoal:
    """An employee's nutrition target for a single meal."""

    target_calories: int
    calorie_tolerance: int = 150


@dataclass
class Employee:
    """An employee whose meal is being recommended."""

    name: str
    liked_cuisines: list[str] = field(default_factory=list)
    disliked_cuisines: list[str] = field(default_factory=list)
    dietary_restrictions: list[str] = field(default_factory=list)
    nutrition_goal: NutritionGoal | None = None
    recent_restaurant_ids: list[str] = field(default_factory=list)
    recent_meal_names: list[str] = field(default_factory=list)


@dataclass
class MealOption:
    """A single dish/meal offered by a restaurant."""

    name: str
    cuisine: str
    calories: int
    dine_in_minutes: int = 20
    tags: list[str] = field(default_factory=list)


@dataclass
class Restaurant:
    """A nearby restaurant and the meal options it offers."""

    id: str
    name: str
    distance_minutes: int
    supports_delivery: bool = False
    menu: list[MealOption] = field(default_factory=list)


@dataclass
class DecisionContext:
    """The situational context for a single recommendation request."""

    break_minutes: int
    weather: Weather = Weather.MILD


@dataclass
class Recommendation:
    """A single ranked recommendation returned by the engine."""

    restaurant: Restaurant
    meal: MealOption
    score: float
    reasons: list[str] = field(default_factory=list)
