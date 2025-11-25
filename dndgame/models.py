from __future__ import annotations

from dataclasses import dataclass, field

# === Exceptions ==========================================================


class GameError(Exception):
    """Base exception for all game-related errors.

    All custom exceptions in this project inherit from :class:`GameError`,
    which itself inherits from :class:`Exception` / :class:`BaseException`.
    """


class InvalidStatError(GameError):
    """Raised when a character or enemy stat (HP, strength, etc.) is invalid."""


class InvalidInputError(GameError):
    """Raised when user input fails validation."""


class CharacterDeadError(GameError):
    """Raised when an action is attempted on a dead entity."""


# === Races and configuration ============================================


@dataclass(frozen=True)
class Race:
    """Configuration for a character race.

    Attributes:
        name: Lowercase identifier for the race (e.g. ``"human"``).
        hp_bonus: Hit-point bonus applied to the base HP.
        strength_bonus: Strength modifier bonus.
        dexterity_bonus: Dexterity modifier bonus.

    Adding a new race is as simple as creating a new :class:`Race` instance
    and inserting it into :data:`RACE_CONFIG`.  This directly addresses the
    TODO item *"Code is not optimized for adding a new character race"*.

    """

    name: str
    hp_bonus: int = 0
    strength_bonus: int = 0
    dexterity_bonus: int = 0


#: Central race registry (easy to extend with new races).
RACE_CONFIG: dict[str, Race] = {
    "human": Race("human"),
    "elf": Race("elf", dexterity_bonus=1),
    "orc": Race("orc", strength_bonus=2),
    # New race added as requested in the TODO list:
    "dragonborn": Race("dragonborn", hp_bonus=2, strength_bonus=1),
}


def normalise_key(value: str) -> str:
    """Normalise user-provided keys (names, races).

    This function demonstrates :py:meth:`str.strip` and
    :py:meth:`str.lower` and is reused across the CLI and tests.

    Example:
        >>> normalise_key("  Elf  ")
        'elf'

    """
    return value.strip().lower()


# === Weapons and spells (stretch goals) =================================


@dataclass
class Weapon:
    """Represents a weapon with simple damage dice.

    Attributes:
        name: Display name, e.g. ``"Longsword"``.
        dice: Damage dice in ``"XdY"`` notation, e.g. ``"1d8"``.

    """

    name: str
    dice: str


@dataclass
class Spell:
    """Represents a simple spell for optional spellcasting.

    Attributes:
        name: Name of the spell.
        dice: Damage (or healing) dice in ``"XdY"`` notation.
        healing: Whether the spell heals the caster/target instead of
            dealing damage.

    """

    name: str
    dice: str
    healing: bool = False


# === Core entity hierarchy ==============================================


@dataclass
class Entity:
    """Base class for anything that can participate in combat.

    Attributes:
        name: Display name.
        max_hp: Maximum hit points (must be > 0).
        hp: Current hit points (0 <= hp <= max_hp).
        strength: Strength modifier used for physical attacks.
        dexterity: Dexterity modifier used for some rules.
        armor_class: Threshold that attack rolls must meet or exceed.
        race: Race key that must exist in :data:`RACE_CONFIG`.

    """

    name: str
    max_hp: int
    hp: int
    strength: int
    dexterity: int
    armor_class: int
    race: str

    def __post_init__(self) -> None:
        """Initialise the entity after dataclass creation.

        Normalise the race name, apply race bonuses, and validate core stats.
        """
        self.race = normalise_key(self.race)
        self._apply_race_bonuses()
        self._validate_stats()

    # --- basic behaviours ---------------------------------------------

    @property
    def alive(self) -> bool:
        """Return ``True`` if this entity still has positive HP."""
        return self.hp > 0

    def _apply_race_bonuses(self) -> None:
        """Apply race configuration bonuses (HP, strength, dexterity)."""
        if self.race not in RACE_CONFIG:
            raise InvalidStatError(f"Unknown race: {self.race}")
        race_cfg = RACE_CONFIG[self.race]
        self.max_hp += race_cfg.hp_bonus
        self.hp = min(self.max_hp, self.hp + race_cfg.hp_bonus)
        self.strength += race_cfg.strength_bonus
        self.dexterity += race_cfg.dexterity_bonus

    def _validate_stats(self) -> None:
        """Validate stat ranges and invariants (S1, S3)."""
        if self.max_hp <= 0:
            raise InvalidStatError("max_hp must be > 0")
        if not (0 <= self.hp <= self.max_hp):
            raise InvalidStatError("hp must be between 0 and max_hp")
        if self.armor_class <= 0:
            raise InvalidStatError("armor_class must be > 0")
        # Internal invariant useful when running tests under ``-O`` disabled.
        assert 0 <= self.hp <= self.max_hp

    def take_damage(self, amount: int) -> None:
        """Apply damage to the entity, never dropping below 0 HP.

        Args:
            amount: Non-negative damage value.

        Raises:
            InvalidStatError: If ``amount`` is negative.
            CharacterDeadError: If called on a dead entity.

        """
        if amount < 0:
            raise InvalidStatError("damage amount cannot be negative")
        if not self.alive:
            raise CharacterDeadError(f"{self.name} is already dead.")
        self.hp = max(0, self.hp - amount)
        assert 0 <= self.hp <= self.max_hp

    def heal(self, amount: int) -> None:
        """Heal the entity by a non-negative amount without exceeding max HP."""
        if amount < 0:
            raise InvalidStatError("heal amount cannot be negative")
        if not self.alive:
            # In many games you cannot heal a dead character without magic.
            raise CharacterDeadError(f"{self.name} cannot be healed while dead.")
        self.hp = min(self.max_hp, self.hp + amount)
        assert 0 <= self.hp <= self.max_hp

    def __str__(self) -> str:
        """Return a concise, human-readable status string."""
        return f"{self.name} (HP: {self.hp}/{self.max_hp}, AC: {self.armor_class})"


@dataclass
class Character(Entity):
    """Represents a player-controlled character.

    Attributes extend :class:`Entity` with:

        level: Character level used for a very simple leveling system.
        xp: Accumulated experience points.
        weapon: Currently equipped weapon (may be ``None``).
        spells: List of known spells.
    """

    level: int = 1
    xp: int = 0
    weapon: Weapon | None = None
    spells: list[Spell] = field(default_factory=list)
    is_player: bool = True

    def gain_xp(self, amount: int) -> None:
        """Increase experience points and level up when thresholds are met.

        Very simple rule for demonstration purposes: every 100 XP grants a
        new level and heals the character slightly.

        Example:
            >>> c = Character("Hero", 10, 10, 1, 1, 10, "human")
            >>> c.gain_xp(120)
            >>> c.level
            2

        """
        if amount < 0:
            raise InvalidStatError("XP amount cannot be negative")
        self.xp += amount
        while self.xp >= self.level * 100:
            self.level += 1
            # Reward a small heal on level-up.
            self.heal(2)

    def equip_weapon(self, weapon: Weapon) -> None:
        """Equip a new weapon."""
        self.weapon = weapon

    def learn_spell(self, spell: Spell) -> None:
        """Add a spell to the character's spell list."""
        self.spells.append(spell)


@dataclass
class Enemy(Entity):
    """Represents a non-player enemy character.

    Attributes extend :class:`Entity` with:

        difficulty: Arbitrary difficulty label (e.g. ``"easy"``).
        is_boss: Whether this enemy is considered a boss.
    """

    difficulty: str = "normal"
    is_boss: bool = False
    is_player: bool = False
