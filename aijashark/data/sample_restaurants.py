"""Sample restaurant data used for demos and tests."""

from ..models import MealOption, Restaurant


def sample_restaurants() -> list[Restaurant]:
    """A small, hard-coded set of nearby restaurants for demo purposes."""

    return [
        Restaurant(
            id="green-bowl",
            name="Green Bowl Salads",
            distance_minutes=4,
            supports_delivery=True,
            menu=[
                MealOption(
                    name="Quinoa Power Bowl",
                    cuisine="healthy",
                    calories=550,
                    dine_in_minutes=15,
                    tags=["healthy", "vegetarian", "vegan", "gluten-free"],
                ),
                MealOption(
                    name="Grilled Chicken Salad",
                    cuisine="healthy",
                    calories=480,
                    dine_in_minutes=15,
                    tags=["healthy", "gluten-free"],
                ),
            ],
        ),
        Restaurant(
            id="thai-corner",
            name="Thai Corner",
            distance_minutes=8,
            supports_delivery=True,
            menu=[
                MealOption(
                    name="Pad Thai",
                    cuisine="thai",
                    calories=700,
                    dine_in_minutes=25,
                    tags=["vegetarian"],
                ),
                MealOption(
                    name="Green Curry",
                    cuisine="thai",
                    calories=650,
                    dine_in_minutes=25,
                    tags=["gluten-free"],
                ),
            ],
        ),
        Restaurant(
            id="burger-yard",
            name="Burger Yard",
            distance_minutes=10,
            supports_delivery=False,
            menu=[
                MealOption(
                    name="Classic Cheeseburger",
                    cuisine="american",
                    calories=900,
                    dine_in_minutes=30,
                    tags=[],
                ),
                MealOption(
                    name="Veggie Burger",
                    cuisine="american",
                    calories=600,
                    dine_in_minutes=30,
                    tags=["vegetarian"],
                ),
            ],
        ),
    ]
