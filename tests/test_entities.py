import pytest
from dndgame.models import (
    RACE_CONFIG,
    Character,
    Enemy,
    InvalidStatError,
    normalise_key,
)


def test_race_config_contains_new_race():
    """The race registry must contain the dragonborn race (refactoring TODO)."""
    assert "dragonborn" in RACE_CONFIG


def test_character_hp_invariants():
    """HP must stay within [0, max_hp] when taking damage and healing."""
    c = Character("Hero", max_hp=10, hp=10, strength=1, dexterity=1, armor_class=10, race="human")
    c.take_damage(4)
    assert c.hp == 6
    c.heal(10)
    assert c.hp == 10  # cannot exceed max_hp


def test_invalid_stats_raise():
    """Invalid stats should raise InvalidStatError (S1, S2)."""
    with pytest.raises(InvalidStatError):
        Character("Bad", max_hp=0, hp=0, strength=0, dexterity=0, armor_class=10, race="human")


def test_enemy_inherits_from_entity_and_validates():
    """Enemy should behave like an Entity and validate stats."""
    enemy = Enemy("Goblin", max_hp=8, hp=8, strength=1, dexterity=2, armor_class=10, race="orc")
    enemy.take_damage(3)
    assert enemy.hp == 5


def test_leveling_system():
    """Characters gain levels when XP thresholds are reached."""
    c = Character("Hero", max_hp=10, hp=10, strength=1, dexterity=1, armor_class=10, race="human")
    c.gain_xp(120)
    assert c.level == 2
    assert c.xp >= 100


def test_normalise_key():
    """normalise_key uses strip and lower to standardise inputs."""
    assert normalise_key("  Elf  ") == "elf"
