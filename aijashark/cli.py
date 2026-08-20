"""Command line interface for AiJaShark.

Run with ``python -m aijashark`` to get a demo recommendation using the
bundled sample restaurant data.
"""

from __future__ import annotations

import argparse

from .data import sample_restaurants
from .engine import RecommendationEngine
from .models import DecisionContext, Employee, NutritionGoal, Weather


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aijashark",
        description="Get a lunch/dinner recommendation based on your context.",
    )
    parser.add_argument("--name", default="Employee", help="Your name")
    parser.add_argument(
        "--break-minutes", type=int, default=30, help="Minutes available for your break"
    )
    parser.add_argument(
        "--weather",
        choices=[w.value for w in Weather],
        default=Weather.MILD.value,
        help="Current weather condition",
    )
    parser.add_argument(
        "--target-calories", type=int, default=600, help="Target calories for this meal"
    )
    parser.add_argument(
        "--liked-cuisine",
        action="append",
        default=[],
        dest="liked_cuisines",
        help="A cuisine you like (repeatable)",
    )
    parser.add_argument("--top", type=int, default=3, help="Number of recommendations to show")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    employee = Employee(
        name=args.name,
        liked_cuisines=args.liked_cuisines,
        nutrition_goal=NutritionGoal(target_calories=args.target_calories),
    )
    context = DecisionContext(
        break_minutes=args.break_minutes,
        weather=Weather(args.weather),
    )

    engine = RecommendationEngine()
    recommendations = engine.recommend(
        employee, sample_restaurants(), context, top_n=args.top
    )

    if not recommendations:
        print("No feasible recommendations found for your current context.")
        return 1

    print(f"Recommendations for {employee.name}:")
    for rank, rec in enumerate(recommendations, start=1):
        print(f"{rank}. {rec.meal.name} @ {rec.restaurant.name} (score: {rec.score:.1f})")
        for reason in rec.reasons:
            print(f"   - {reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
