from __future__ import annotations

import random
from dataclasses import dataclass

from .models import Character, CharacterDeadError, Enemy, Entity, InvalidStatError, Spell, Weapon

# === Dice utilities ======================================================


def roll_dice(sides: int) -> int:
    """Roll a single dice with the given number of sides.

    Args:
        sides: Number of sides (must be >= 2).

    Returns:
        Random integer in the range [1, ``sides``].

    Raises:
        InvalidStatError: If ``sides`` is less than 2.

    """
    if sides < 2:
        raise InvalidStatError("Dice must have at least 2 sides.")
    return random.randint(1, sides)


def roll_many(sides: int, times: int) -> list[int]:
    """Roll a dice multiple times and return a list of results.

    Demonstrates the use of a list comprehension as requested in the
    TODO list ("Convert loops to functional programming").
    """
    if times < 1:
        raise InvalidStatError("Must roll at least once.")
    return [roll_dice(sides) for _ in range(times)]


def parse_dice_notation(notation: str) -> tuple[int, int]:
    """Parse a simple ``"XdY"`` dice notation string.

    Example:
        >>> parse_dice_notation("2d6")
        (2, 6)

    """
    count_text, sides_text = notation.lower().split("d", 1)
    return int(count_text), int(sides_text)


def roll_from_notation(notation: str) -> int:
    """Roll damage based on ``"XdY"`` notation."""
    count, sides = parse_dice_notation(notation)
    rolls = roll_many(sides, count)
    return sum(rolls)


# === Attack and damage calculation ======================================


@dataclass
class AttackResult:
    """Detailed description of a single attack resolution."""

    attacker_name: str
    defender_name: str
    d20: int
    total: int
    hit: bool
    damage: int
    defender_hp_after: int


def attack_roll(attacker: Entity, defender: Entity) -> dict[str, int | bool]:
    """Perform an attack roll from attacker to defender.

    Returns a dictionary with the raw d20 roll, the total including
    strength modifier, and whether the attack hits the defender's armor
    class.
    """
    d20 = roll_dice(20)
    total = d20 + attacker.strength
    hit = total >= defender.armor_class
    return {"d20": d20, "total": total, "hit": hit}


def damage_roll(attacker: Character | Enemy) -> int:
    """Calculate damage for a successful attack.

    If the attacker has a weapon, that weapon's dice are used. Otherwise a
    default ``1d4`` unarmed attack is used.
    """
    base_notation = "1d4"
    weapon: Weapon | None = getattr(attacker, "weapon", None)
    if weapon is not None:
        base_notation = weapon.dice
    return max(1, roll_from_notation(base_notation) + attacker.strength)


def spell_damage(attacker: Character, spell: Spell) -> int:
    """Calculate damage or healing for a spell.

    For simplicity, we treat spells as either pure damage or pure healing.
    """
    amount = roll_from_notation(spell.dice)
    return amount


# === Combat engine ======================================================


class Combat:
    """Orchestrate a duel between a :class:`Character` and an :class:`Enemy`.

    This class replaces the earlier ``simple_combat`` function mentioned in
    the TODO list and makes it easier to extend the combat system.
    """

    def __init__(self, player: Character, enemy: Enemy) -> None:
        self.player = player
        self.enemy = enemy
        self.round: int = 1
        self.history: list[AttackResult] = []

    def _perform_single_attack(self, attacker: Entity, defender: Entity) -> AttackResult:
        """Resolve a single attack action within the current combat round."""
        if not attacker.alive:
            raise CharacterDeadError(f"{attacker.name} cannot attack; already dead.")
        if not defender.alive:
            raise CharacterDeadError(f"{defender.name} is already dead.")

        roll_info = attack_roll(attacker, defender)
        hit = bool(roll_info["hit"])
        damage = 0
        if hit:
            damage = damage_roll(attacker)  # type: ignore[arg-type]
            defender.take_damage(damage)

        result = AttackResult(
            attacker_name=attacker.name,
            defender_name=defender.name,
            d20=int(roll_info["d20"]),
            total=int(roll_info["total"]),
            hit=hit,
            damage=damage,
            defender_hp_after=defender.hp,
        )
        self.history.append(result)
        return result

    def step(self) -> None:
        """Play a single round of combat.

        The player attacks first, followed by the enemy if still alive.
        """
        if not self.player.alive or not self.enemy.alive:
            # Nothing to do; combat is effectively finished.
            return

        self._perform_single_attack(self.player, self.enemy)
        if self.enemy.alive:
            self._perform_single_attack(self.enemy, self.player)
        self.round += 1

    def run(self) -> str:
        """Run the combat loop until one side is defeated.

        Returns:
            ``"player"`` if the player wins, ``"enemy"`` otherwise.

        The logic explicitly handles the case where the player already has
        0 HP before the combat starts.

        """
        if not self.player.alive and self.enemy.alive:
            return "enemy"
        if not self.enemy.alive and self.player.alive:
            return "player"

        while self.player.alive and self.enemy.alive:
            self.step()

        # Final winner once the loop ends.
        return "player" if self.player.alive else "enemy"

    def successful_attacks(self) -> list[AttackResult]:
        """Return all successful attacks recorded in this combat."""
        return list(filter(lambda result: result.hit, self.history))


        return "player" if self.player.alive else "enemy"
