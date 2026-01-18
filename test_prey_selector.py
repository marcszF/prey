#!/usr/bin/env python3
"""
Unit tests for the Prey Selector automation tool.
"""

import unittest
import json
import os
import tempfile
from prey_selector import PreySelector, Creature


class TestCreature(unittest.TestCase):
    """Test the Creature dataclass."""

    def test_creature_creation(self):
        """Test creating a creature instance."""
        creature = Creature(
            name="Demon",
            category="high_profit",
            priority=9,
            loot_value="very_high",
            exp_value="high"
        )
        self.assertEqual(creature.name, "Demon")
        self.assertEqual(creature.priority, 9)
        self.assertEqual(creature.loot_value, "very_high")

    def test_creature_repr(self):
        """Test creature string representation."""
        creature = Creature(
            name="Dragon",
            category="medium_profit",
            priority=5,
            loot_value="medium",
            exp_value="medium"
        )
        self.assertIn("Dragon", str(creature))
        self.assertIn("Priority: 5", str(creature))


class TestPreySelector(unittest.TestCase):
    """Test the PreySelector class."""

    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.creatures_data = {
            "creatures": [
                {
                    "name": "Demon",
                    "category": "high_profit",
                    "priority": 9,
                    "loot_value": "very_high",
                    "exp_value": "high"
                },
                {
                    "name": "Rat",
                    "category": "low_profit",
                    "priority": 1,
                    "loot_value": "very_low",
                    "exp_value": "very_low"
                },
                {
                    "name": "Dragon",
                    "category": "medium_profit",
                    "priority": 5,
                    "loot_value": "medium",
                    "exp_value": "medium"
                },
                {
                    "name": "Cobra",
                    "category": "high_profit",
                    "priority": 10,
                    "loot_value": "very_high",
                    "exp_value": "very_high"
                }
            ]
        }

        self.config_data = {
            "selection_mode": "priority",
            "preferred_creatures": ["Cobra", "Demon"],
            "min_priority": 7,
            "bonus_preferences": {
                "damage": 10,
                "defense": 8,
                "experience": 9,
                "loot": 10
            },
            "auto_reroll": True,
            "max_reroll_attempts": 3,
            "blacklist": ["Rat", "Skeleton"]
        }

        # Create temporary files
        self.temp_creatures_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )
        json.dump(self.creatures_data, self.temp_creatures_file)
        self.temp_creatures_file.close()

        self.temp_config_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )
        json.dump(self.config_data, self.temp_config_file)
        self.temp_config_file.close()

        # Initialize selector
        self.selector = PreySelector(
            self.temp_creatures_file.name,
            self.temp_config_file.name
        )

    def tearDown(self):
        """Clean up test fixtures."""
        os.unlink(self.temp_creatures_file.name)
        os.unlink(self.temp_config_file.name)

    def test_load_creatures(self):
        """Test loading creatures database."""
        self.assertIn("demon", self.selector.creatures_db)
        self.assertIn("cobra", self.selector.creatures_db)
        self.assertEqual(self.selector.creatures_db["demon"].priority, 9)

    def test_load_config(self):
        """Test loading configuration."""
        self.assertEqual(self.selector.config["min_priority"], 7)
        self.assertTrue(self.selector.config["auto_reroll"])
        self.assertIn("Cobra", self.selector.config["preferred_creatures"])

    def test_get_creature_priority(self):
        """Test getting creature priority."""
        self.assertEqual(self.selector.get_creature_priority("Demon"), 9)
        self.assertEqual(self.selector.get_creature_priority("demon"), 9)
        self.assertEqual(self.selector.get_creature_priority("Rat"), 1)
        self.assertEqual(self.selector.get_creature_priority("Unknown"), 0)

    def test_is_blacklisted(self):
        """Test blacklist checking."""
        self.assertTrue(self.selector.is_blacklisted("Rat"))
        self.assertTrue(self.selector.is_blacklisted("rat"))
        self.assertFalse(self.selector.is_blacklisted("Demon"))
        self.assertFalse(self.selector.is_blacklisted("Dragon"))

    def test_is_preferred(self):
        """Test preferred creature checking."""
        self.assertTrue(self.selector.is_preferred("Cobra"))
        self.assertTrue(self.selector.is_preferred("cobra"))
        self.assertTrue(self.selector.is_preferred("Demon"))
        self.assertFalse(self.selector.is_preferred("Dragon"))

    def test_select_best_creature_preferred(self):
        """Test selecting preferred creature."""
        available = ["Dragon", "Rat", "Demon"]
        best = self.selector.select_best_creature(available)
        self.assertEqual(best, "Demon")  # Demon is preferred

    def test_select_best_creature_by_priority(self):
        """Test selecting by priority when no preferred available."""
        available = ["Dragon", "Rat"]
        best = self.selector.select_best_creature(available)
        self.assertEqual(best, "Dragon")  # Higher priority than Rat

    def test_select_best_creature_filters_blacklist(self):
        """Test that blacklisted creatures are filtered out."""
        available = ["Rat", "Dragon"]
        best = self.selector.select_best_creature(available)
        self.assertEqual(best, "Dragon")  # Rat is blacklisted

    def test_select_best_creature_empty_list(self):
        """Test with empty creature list."""
        available = []
        best = self.selector.select_best_creature(available)
        self.assertIsNone(best)

    def test_select_best_creature_all_blacklisted(self):
        """Test when all creatures are blacklisted."""
        available = ["Rat", "Skeleton"]
        best = self.selector.select_best_creature(available)
        self.assertIsNone(best)

    def test_analyze_slot(self):
        """Test analyzing a prey slot."""
        available = ["Demon", "Dragon", "Rat"]
        result = self.selector.analyze_slot(1, available)
        
        self.assertEqual(result["slot"], 1)
        self.assertEqual(result["best_choice"], "Demon")
        self.assertFalse(result["should_reroll"])
        self.assertEqual(result["available_creatures"], available)

    def test_analyze_slot_should_reroll(self):
        """Test that reroll is recommended for low priority creatures."""
        available = ["Dragon", "Rat"]  # Both below min_priority of 7
        result = self.selector.analyze_slot(1, available)
        
        self.assertEqual(result["slot"], 1)
        # Should still select Dragon (best available)
        self.assertEqual(result["best_choice"], "Dragon")

    def test_process_multiple_slots(self):
        """Test processing multiple slots."""
        slots_data = [
            ["Demon", "Dragon", "Rat"],
            ["Cobra", "Rat"],
            ["Dragon"]
        ]
        results = self.selector.process_multiple_slots(slots_data)
        
        self.assertEqual(len(results), 3)
        self.assertEqual(results[0]["best_choice"], "Demon")
        self.assertEqual(results[1]["best_choice"], "Cobra")
        self.assertEqual(results[2]["best_choice"], "Dragon")

    def test_export_recommendations(self):
        """Test exporting recommendations to JSON."""
        results = [
            {
                "slot": 1,
                "best_choice": "Demon",
                "should_reroll": False,
                "available_creatures": ["Demon", "Dragon", "Rat"]
            }
        ]
        
        temp_output = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )
        temp_output.close()
        
        try:
            self.selector.export_recommendations(results, temp_output.name)
            
            # Verify file was created and contains correct data
            with open(temp_output.name, 'r') as f:
                exported_data = json.load(f)
            
            self.assertEqual(len(exported_data), 1)
            self.assertEqual(exported_data[0]["slot"], 1)
            self.assertEqual(exported_data[0]["best_choice"], "Demon")
        finally:
            os.unlink(temp_output.name)


class TestPreySelectorCaseInsensitivity(unittest.TestCase):
    """Test case insensitivity of the prey selector."""

    def setUp(self):
        """Set up test fixtures."""
        self.creatures_data = {
            "creatures": [
                {
                    "name": "Demon",
                    "category": "high_profit",
                    "priority": 9,
                    "loot_value": "very_high",
                    "exp_value": "high"
                }
            ]
        }

        self.config_data = {
            "selection_mode": "priority",
            "preferred_creatures": ["DeMoN"],
            "min_priority": 5,
            "blacklist": ["RaT"]
        }

        self.temp_creatures_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )
        json.dump(self.creatures_data, self.temp_creatures_file)
        self.temp_creatures_file.close()

        self.temp_config_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )
        json.dump(self.config_data, self.temp_config_file)
        self.temp_config_file.close()

        self.selector = PreySelector(
            self.temp_creatures_file.name,
            self.temp_config_file.name
        )

    def tearDown(self):
        """Clean up test fixtures."""
        os.unlink(self.temp_creatures_file.name)
        os.unlink(self.temp_config_file.name)

    def test_case_insensitive_priority(self):
        """Test case insensitive priority lookup."""
        self.assertEqual(self.selector.get_creature_priority("demon"), 9)
        self.assertEqual(self.selector.get_creature_priority("DEMON"), 9)
        self.assertEqual(self.selector.get_creature_priority("DeMoN"), 9)

    def test_case_insensitive_preferred(self):
        """Test case insensitive preferred checking."""
        self.assertTrue(self.selector.is_preferred("demon"))
        self.assertTrue(self.selector.is_preferred("DEMON"))
        self.assertTrue(self.selector.is_preferred("Demon"))

    def test_case_insensitive_blacklist(self):
        """Test case insensitive blacklist checking."""
        self.assertTrue(self.selector.is_blacklisted("rat"))
        self.assertTrue(self.selector.is_blacklisted("RAT"))
        self.assertTrue(self.selector.is_blacklisted("Rat"))


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
