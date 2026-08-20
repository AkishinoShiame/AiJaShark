"""Tests for the bundled sample restaurant data."""

from aijashark.data import sample_restaurants


def test_sample_restaurants_have_menus():
    restaurants = sample_restaurants()

    assert len(restaurants) > 0
    for restaurant in restaurants:
        assert restaurant.menu, f"{restaurant.name} should have at least one meal"
