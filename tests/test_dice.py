import random

from dndgame.combat import parse_dice_notation, roll_from_notation


def test_parse_dice_notation():
    """parse_dice_notation should split XdY strings into integers."""
    assert parse_dice_notation("1d6") == (1, 6)
    assert parse_dice_notation("2d10") == (2, 10)


def test_roll_from_notation_range():
    """roll_from_notation should respect dice ranges."""
    random.seed(0)
    value = roll_from_notation("2d6")
    assert 2 <= value <= 12
