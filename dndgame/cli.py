from __future__ import annotations

from collections.abc import Iterable

from .combat import Combat
from .models import RACE_CONFIG, Character, Enemy, Weapon, normalise_key


def _prompt_non_empty(prompt: str) -> str:
    """Prompt the user until they enter a non-empty string.

    Raises :class:`InvalidInputError` if input is only whitespace. The
    function is intentionally simple to keep the focus on validation.
    """
    while True:
        value = input(prompt)
        cleaned = value.strip()
        if cleaned:
            return cleaned
        print("Input cannot be empty. Please try again.")


def _prompt_choice(prompt: str, options: Iterable[str]) -> str:
    """Prompt the user to choose one of several options.

    Args:
        prompt: Human-readable question.
        options: Iterable of acceptable (normalised) options.

    Returns:
        The normalised user choice.

    """
    option_list: list[str] = [normalise_key(o) for o in options]
    while True:
        value = input(prompt)
        key = normalise_key(value)
        if key in option_list:
            return key
        print(f"Please choose one of: {', '.join(option_list)}")


def build_default_player(name: str, race: str) -> Character:
    """Create a default :class:`Character` for the CLI demo."""
    character = Character(
        name=name, max_hp=20, hp=20, strength=3, dexterity=2, armor_class=12, race=race
    )
    sword = Weapon("Longsword", "1d8")
    character.equip_weapon(sword)
    return character


def main_cli() -> None:
    """Run a simple duel between a player and a goblin via the CLI."""
    print("Welcome to the D&D combat demo!\n")
    name = _prompt_non_empty("Enter hero name: ")
    race = _prompt_choice("Choose a race (human, elf, orc, dragonborn): ", RACE_CONFIG.keys())

    player = build_default_player(name, race)
    goblin = Enemy(
        "Goblin",
        max_hp=12,
        hp=12,
        strength=1,
        dexterity=3,
        armor_class=11,
        race="orc",
        difficulty="easy",
    )

    combat = Combat(player, goblin)
    winner = combat.run()

    print("\nCombat finished!")
    print(f"Winner: {winner}")
    print(f"Player status: {player}")
    print(f"Enemy status: {goblin}")
