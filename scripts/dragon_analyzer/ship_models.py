"""
Ship data models and battle validation for Game of Thrones: Dragon Fire.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from enum import Enum


class ShipType(str, Enum):
    """Types of ships in the game."""
    TRANSPORT = "Transport"
    WARSHIP = "Warship"
    FLAGSHIP = "Flagship"
    RAIDER = "Raider"


class Ship(BaseModel):
    """Ship model with level and type."""
    name: str
    level: int = Field(ge=1, le=50, description="Ship level (1-50)")
    ship_type: ShipType
    attack: Optional[int] = None
    defense: Optional[int] = None
    speed: Optional[int] = None
    capacity: Optional[int] = None


class BattleValidationResult(BaseModel):
    """Result of battle validation."""
    is_valid: bool
    message: str
    attacker_level: int
    target_level: int
    level_difference: int


def validate_ship_battle(attacker_ship: Ship, target_ship: Ship) -> BattleValidationResult:
    """
    Validate that a ship battle follows the level restriction rule.
    
    Rule: A ship can only attack targets equal to or lower than its own level.
    
    Args:
        attacker_ship: The attacking ship
        target_ship: The target ship
        
    Returns:
        BattleValidationResult with validation outcome
    """
    level_diff = target_ship.level - attacker_ship.level
    
    if level_diff > 0:
        return BattleValidationResult(
            is_valid=False,
            message=(
                f"Invalid battle: {attacker_ship.name} (Lv.{attacker_ship.level}) "
                f"cannot attack {target_ship.name} (Lv.{target_ship.level}). "
                f"Max end-to-end battle must only attack ships equal to or lower than attacker's level."
            ),
            attacker_level=attacker_ship.level,
            target_level=target_ship.level,
            level_difference=level_diff
        )
    
    return BattleValidationResult(
        is_valid=True,
        message=(
            f"Valid battle: {attacker_ship.name} (Lv.{attacker_ship.level}) "
            f"can attack {target_ship.name} (Lv.{target_ship.level})"
        ),
        attacker_level=attacker_ship.level,
        target_level=target_ship.level,
        level_difference=level_diff
    )


def get_valid_targets(attacker_ship: Ship, available_targets: list[Ship]) -> list[Ship]:
    """
    Filter available targets to only those the attacker can legally attack.
    
    Args:
        attacker_ship: The attacking ship
        available_targets: List of potential target ships
        
    Returns:
        Filtered list of valid targets
    """
    return [
        target for target in available_targets
        if validate_ship_battle(attacker_ship, target).is_valid
    ]