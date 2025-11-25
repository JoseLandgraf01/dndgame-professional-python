# D&D Combat Game – Professional Python Practices

This repository contains a small, text-based Dungeons & Dragons–style combat game
used to practise **professional Python development**:

- Clean OOP design (`Entity`, `Character`, `Enemy`, `Combat`)
- Modern Python features (dataclasses, type hints, properties)
- Static type checking with **mypy** in `--strict` mode
- Linting & formatting with **ruff**
- Unit tests with **pytest**

The game lets a player-controlled character duel a goblin enemy using a simple
yet extensible combat system (dice, weapons, races, XP, etc.).

---

## Project structure

```text
dndgame/
  __init__.py        # Package interface
  models.py          # Entity, Character, Enemy, races, weapons, spells
  combat.py          # Dice helpers, attack/damage logic, Combat class
  cli.py             # Command-line interface with input validation
  dm.py              # DungeonMaster stub (optional LLM integration)

tests/
  test_entities.py
  test_combat.py
  test_dice.py

main.py              # Entry point (runs the CLI)
README.md
requirements.txt
pyproject.toml       # Ruff configuration
TODO.txt             # Original assignment checklist
