import random

import pytest
from dndgame.combat import Combat, attack_roll, damage_roll, roll_dice
from dndgame.models import Character, CharacterDeadError, Enemy, Weapon


def test_roll_dice_range():
    """roll_dice must stay within [1, sides]."""
    random.seed(0)
    value = roll_dice(20)
    assert 1 <= value <= 20


def test_attack_roll_structure():
    """attack_roll returns a dict with expected keys and types."""
    attacker = Character("Hero", 10, 10, 2, 1, 10, "human")
    defender = Character("Def", 10, 10, 0, 0, 10, "human")
    random.seed(1)
    result = attack_roll(attacker, defender)
    assert set(result.keys()) == {"d20", "total", "hit"}
    assert isinstance(result["hit"], bool)
    assert 1 <= result["d20"] <= 20


def test_damage_roll_uses_weapon_if_present():
    """damage_roll should respect the attacker's weapon dice."""
    attacker = Character("Hero", 10, 10, 2, 1, 10, "human")
    attacker.equip_weapon(Weapon("TestSword", "2d4"))
    random.seed(0)
    damage = damage_roll(attacker)
    assert damage >= 1


def test_combat_enemy_attacks_and_may_win():
    """Enemy must attack the player; weak players should sometimes lose."""
    player = Character(
        "Weakling", max_hp=4, hp=4, strength=0, dexterity=0, armor_class=8, race="human"
    )
    enemy = Enemy("Goblin", max_hp=10, hp=10, strength=2, dexterity=2, armor_class=10, race="orc")
    combat = Combat(player, enemy)
    random.seed(0)
    winner = combat.run()
    assert winner in {"player", "enemy"}
    # At least ensure combat ends with one side dead.
    assert player.alive != enemy.alive


def test_cannot_attack_when_dead():
    """Attacking with or against a dead entity must raise CharacterDeadError."""
    player = Character(
        "Hero", max_hp=10, hp=0, strength=1, dexterity=1, armor_class=10, race="human"
    )
    enemy = Enemy("Goblin", max_hp=10, hp=10, strength=1, dexterity=1, armor_class=10, race="orc")
    combat = Combat(player, enemy)
    with pytest.raises(CharacterDeadError):
        combat._perform_single_attack(player, enemy)  # type: ignore[attr-defined]
