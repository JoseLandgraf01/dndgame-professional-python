"""Public interface for the :mod:`dndgame` package.

This package implements a small, text-based Dungeons & Dragons style combat
game, designed to practise professional Python practices:

* Clean OOP design (Entity, Character, Enemy, Combat)
* Comprehensive type hints suitable for ``mypy --strict``
* Docstrings and examples
* Unit tests with :mod:`pytest`
* Simple weapon, spell, and leveling systems
"""

from .combat import Combat, attack_roll, damage_roll, roll_dice, roll_many
from .dm import DungeonMaster
from .models import (
    RACE_CONFIG,
    Character,
    CharacterDeadError,
    Enemy,
    Entity,
    GameError,
    InvalidInputError,
    InvalidStatError,
    Spell,
    Weapon,
)

__all__ = [
    "Entity",
    "Character",
    "Enemy",
    "Weapon",
    "Spell",
    "GameError",
    "InvalidInputError",
    "InvalidStatError",
    "CharacterDeadError",
    "RACE_CONFIG",
    "Combat",
    "attack_roll",
    "damage_roll",
    "roll_dice",
    "roll_many",
    "DungeonMaster",
]

__version__: str = "0.2.0"
