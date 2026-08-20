"""AiJaShark: an AI-powered lunch/dinner recommendation agent.

This package implements a small, dependency-free recommendation engine that
suggests where an employee should eat based on their preferences, dining
history, location, available break window, nutrition goals, weather
conditions, and nearby restaurant data.
"""

from .models import (
    DecisionContext,
    Employee,
    MealOption,
    NutritionGoal,
    Recommendation,
    Restaurant,
    Weather,
)
from .engine import RecommendationEngine

__all__ = [
    "DecisionContext",
    "Employee",
    "MealOption",
    "NutritionGoal",
    "Recommendation",
    "RecommendationEngine",
    "Restaurant",
    "Weather",
]

__version__ = "0.1.0"
