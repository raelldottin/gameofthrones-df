"""
Tests for ship battle validation.
"""
import pytest
import unittest
from scripts.dragon_analyzer.ship_models import (
    Ship,
    ShipType,
    validate_ship_battle,
    get_valid_targets,
    BattleValidationResult,
)


class TestShipBattleValidation(unittest.TestCase):
    """Tests for ship battle level restriction validation."""
    
    def test_attacker_higher_level_than_target_is_valid(self):
        """Attacker can attack lower-level targets."""
        attacker = Ship(name="Flagship", level=10, ship_type=ShipType.FLAGSHIP)
        target = Ship(name="Transport", level=5, ship_type=ShipType.TRANSPORT)
        
        result = validate_ship_battle(attacker, target)
        
        self.assertTrue(result.is_valid)
        self.assertEqual(result.attacker_level, 10)
        self.assertEqual(result.target_level, 5)
        self.assertEqual(result.level_difference, -5)
    
    def test_attacker_same_level_as_target_is_valid(self):
        """Attacker can attack same-level targets."""
        attacker = Ship(name="Warship", level=15, ship_type=ShipType.WARSHIP)
        target = Ship(name="Raider", level=15, ship_type=ShipType.RAIDER)
        
        result = validate_ship_battle(attacker, target)
        
        self.assertTrue(result.is_valid)
        self.assertEqual(result.attacker_level, 15)
        self.assertEqual(result.target_level, 15)
        self.assertEqual(result.level_difference, 0)
    
    def test_attacker_lower_level_than_target_is_invalid(self):
        """Attacker cannot attack higher-level targets."""
        attacker = Ship(name="Transport", level=5, ship_type=ShipType.TRANSPORT)
        target = Ship(name="Flagship", level=10, ship_type=ShipType.FLAGSHIP)
        
        result = validate_ship_battle(attacker, target)
        
        self.assertFalse(result.is_valid)
        self.assertEqual(result.attacker_level, 5)
        self.assertEqual(result.target_level, 10)
        self.assertEqual(result.level_difference, 5)
        self.assertIn("cannot attack", result.message)
        self.assertIn("Max end-to-end battle", result.message)
    
    def test_large_level_difference_is_invalid(self):
        """Large level difference is properly rejected."""
        attacker = Ship(name="Raider", level=1, ship_type=ShipType.RAIDER)
        target = Ship(name="Flagship", level=50, ship_type=ShipType.FLAGSHIP)
        
        result = validate_ship_battle(attacker, target)
        
        self.assertFalse(result.is_valid)
        self.assertEqual(result.level_difference, 49)
    
    def test_get_valid_targets_filters_correctly(self):
        """get_valid_targets returns only valid targets."""
        attacker = Ship(name="Warship", level=20, ship_type=ShipType.WARSHIP)
        targets = [
            Ship(name="Transport 1", level=10, ship_type=ShipType.TRANSPORT),
            Ship(name="Transport 2", level=15, ship_type=ShipType.TRANSPORT),
            Ship(name="Raider", level=20, ship_type=ShipType.RAIDER),
            Ship(name="Warship", level=25, ship_type=ShipType.WARSHIP),
            Ship(name="Flagship", level=30, ship_type=ShipType.FLAGSHIP),
        ]
        
        valid = get_valid_targets(attacker, targets)
        
        self.assertEqual(len(valid), 3)
        self.assertTrue(all(t.level <= 20 for t in valid))
        self.assertEqual(valid[0].name, "Transport 1")
        self.assertEqual(valid[1].name, "Transport 2")
        self.assertEqual(valid[2].name, "Raider")
    
    def test_get_valid_targets_empty_when_all_invalid(self):
        """Returns empty list when all targets are higher level."""
        attacker = Ship(name="Transport", level=1, ship_type=ShipType.TRANSPORT)
        targets = [
            Ship(name="Warship", level=10, ship_type=ShipType.WARSHIP),
            Ship(name="Flagship", level=20, ship_type=ShipType.FLAGSHIP),
        ]
        
        valid = get_valid_targets(attacker, targets)
        
        self.assertEqual(valid, [])
    
    def test_ship_level_bounds(self):
        """Ship level must be between 1 and 50."""
        with self.assertRaises(Exception):
            Ship(name="Invalid", level=0, ship_type=ShipType.TRANSPORT)
        
        with self.assertRaises(Exception):
            Ship(name="Invalid", level=51, ship_type=ShipType.TRANSPORT)
        
        # Valid bounds
        Ship(name="Min", level=1, ship_type=ShipType.TRANSPORT)
        Ship(name="Max", level=50, ship_type=ShipType.TRANSPORT)


class TestShipModel(unittest.TestCase):
    """Tests for Ship model validation."""
    
    def test_ship_creation_with_all_fields(self):
        """Ship can be created with all optional fields."""
        ship = Ship(
            name="Test Ship",
            level=25,
            ship_type=ShipType.WARSHIP,
            attack=1000,
            defense=800,
            speed=50,
            capacity=2000
        )
        
        self.assertEqual(ship.name, "Test Ship")
        self.assertEqual(ship.level, 25)
        self.assertEqual(ship.ship_type, ShipType.WARSHIP)
        self.assertEqual(ship.attack, 1000)
        self.assertEqual(ship.defense, 800)
        self.assertEqual(ship.speed, 50)
        self.assertEqual(ship.capacity, 2000)
    
    def test_ship_type_enum_values(self):
        """All ship types are valid."""
        for ship_type in ShipType:
            ship = Ship(name="Test", level=10, ship_type=ship_type)
            self.assertEqual(ship.ship_type, ship_type)


if __name__ == "__main__":
    unittest.main()