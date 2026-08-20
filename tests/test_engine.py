"""Unit tests for aijashark.engine.RecommendationEngine."""

from aijashark.engine import RecommendationEngine
from aijashark.models import (
    DecisionContext,
    Employee,
    MealOption,
    NutritionGoal,
    Restaurant,
    Weather,
)


def make_restaurant(
    id="r1",
    distance_minutes=5,
    supports_delivery=False,
    meal_name="Test Meal",
    cuisine="test",
    calories=600,
    dine_in_minutes=20,
    tags=None,
):
    return Restaurant(
        id=id,
        name=id,
        distance_minutes=distance_minutes,
        supports_delivery=supports_delivery,
        menu=[
            MealOption(
                name=meal_name,
                cuisine=cuisine,
                calories=calories,
                dine_in_minutes=dine_in_minutes,
                tags=tags or [],
            )
        ],
    )


def make_employee(**kwargs):
    defaults = dict(name="Alice")
    defaults.update(kwargs)
    return Employee(**defaults)


def make_context(break_minutes=60, weather=Weather.MILD):
    return DecisionContext(break_minutes=break_minutes, weather=weather)


class TestFeasibility:
    def test_dietary_restriction_filters_out_meal(self):
        engine = RecommendationEngine()
        employee = make_employee(dietary_restrictions=["vegetarian"])
        restaurant = make_restaurant(tags=[])
        context = make_context()

        assert not engine.is_feasible(employee, restaurant, restaurant.menu[0], context)

    def test_meal_with_matching_tag_is_feasible(self):
        engine = RecommendationEngine()
        employee = make_employee(dietary_restrictions=["vegetarian"])
        restaurant = make_restaurant(tags=["vegetarian"])
        context = make_context()

        assert engine.is_feasible(employee, restaurant, restaurant.menu[0], context)

    def test_break_window_too_short_is_infeasible(self):
        engine = RecommendationEngine()
        employee = make_employee()
        restaurant = make_restaurant(distance_minutes=20, dine_in_minutes=20, supports_delivery=False)
        context = make_context(break_minutes=30)

        # round trip 40 + dine 20 = 60 > 30 minute break
        assert not engine.is_feasible(employee, restaurant, restaurant.menu[0], context)

    def test_delivery_ignores_distance_for_break_window(self):
        engine = RecommendationEngine()
        employee = make_employee()
        restaurant = make_restaurant(distance_minutes=20, dine_in_minutes=20, supports_delivery=True)
        context = make_context(break_minutes=30)

        assert engine.is_feasible(employee, restaurant, restaurant.menu[0], context)


class TestScoring:
    def test_liked_cuisine_scores_higher_than_neutral(self):
        engine = RecommendationEngine()
        context = make_context()
        liked = make_employee(liked_cuisines=["thai"])
        neutral = make_employee()
        restaurant = make_restaurant(cuisine="thai")

        liked_score, _ = engine.score(liked, restaurant, restaurant.menu[0], context)
        neutral_score, _ = engine.score(neutral, restaurant, restaurant.menu[0], context)

        assert liked_score > neutral_score

    def test_disliked_cuisine_scores_lower(self):
        engine = RecommendationEngine()
        context = make_context()
        employee = make_employee(disliked_cuisines=["burger"])
        restaurant = make_restaurant(cuisine="burger")

        score, reasons = engine.score(employee, restaurant, restaurant.menu[0], context)

        assert score < 0
        assert any("dislike" in reason for reason in reasons)

    def test_recent_meal_is_penalized(self):
        engine = RecommendationEngine()
        context = make_context()
        restaurant = make_restaurant(meal_name="Pad Thai")
        fresh_employee = make_employee()
        repeat_employee = make_employee(recent_meal_names=["Pad Thai"])

        fresh_score, _ = engine.score(fresh_employee, restaurant, restaurant.menu[0], context)
        repeat_score, _ = engine.score(repeat_employee, restaurant, restaurant.menu[0], context)

        assert fresh_score > repeat_score

    def test_meal_within_calorie_tolerance_scores_higher(self):
        engine = RecommendationEngine()
        context = make_context()
        employee = make_employee(nutrition_goal=NutritionGoal(target_calories=600, calorie_tolerance=100))
        on_target = make_restaurant(calories=620)
        far_off = make_restaurant(calories=1200)

        on_target_score, _ = engine.score(employee, on_target, on_target.menu[0], context)
        far_off_score, _ = engine.score(employee, far_off, far_off.menu[0], context)

        assert on_target_score > far_off_score

    def test_harsh_weather_favors_delivery(self):
        engine = RecommendationEngine()
        context = make_context(weather=Weather.RAINY)
        employee = make_employee()
        delivery_restaurant = make_restaurant(distance_minutes=15, supports_delivery=True)
        walk_restaurant = make_restaurant(distance_minutes=15, supports_delivery=False)

        delivery_score, _ = engine.score(employee, delivery_restaurant, delivery_restaurant.menu[0], context)
        walk_score, _ = engine.score(employee, walk_restaurant, walk_restaurant.menu[0], context)

        assert delivery_score > walk_score

    def test_mild_weather_does_not_penalize_walk(self):
        engine = RecommendationEngine()
        context = make_context(weather=Weather.MILD)
        employee = make_employee()
        walk_restaurant = make_restaurant(distance_minutes=15, supports_delivery=False)

        score, reasons = engine.score(employee, walk_restaurant, walk_restaurant.menu[0], context)

        assert not any("weather" in reason.lower() for reason in reasons)


class TestRecommend:
    def test_returns_top_n_sorted_by_score(self):
        engine = RecommendationEngine()
        employee = make_employee(liked_cuisines=["thai"])
        context = make_context(break_minutes=60)
        restaurants = [
            make_restaurant(id="a", cuisine="thai", meal_name="Thai Dish"),
            make_restaurant(id="b", cuisine="burger", meal_name="Burger"),
        ]

        recommendations = engine.recommend(employee, restaurants, context, top_n=1)

        assert len(recommendations) == 1
        assert recommendations[0].restaurant.id == "a"

    def test_infeasible_options_are_excluded(self):
        engine = RecommendationEngine()
        employee = make_employee(dietary_restrictions=["vegan"])
        context = make_context(break_minutes=60)
        restaurants = [make_restaurant(tags=[])]

        recommendations = engine.recommend(employee, restaurants, context)

        assert recommendations == []

    def test_empty_restaurant_list_returns_empty(self):
        engine = RecommendationEngine()
        employee = make_employee()
        context = make_context()

        assert engine.recommend(employee, [], context) == []
