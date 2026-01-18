#!/usr/bin/env python3
"""
Prey Creature Selection Automation for Open Tibia Client (OTC)

This script automates the selection of creatures in the Prey System,
helping players choose the best creatures based on priority, loot value,
and experience gain.
"""

import json
import argparse
import sys
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Creature:
    """Represents a creature with its attributes."""
    name: str
    category: str
    priority: int
    loot_value: str
    exp_value: str

    def __repr__(self):
        return f"{self.name} (Priority: {self.priority}, Loot: {self.loot_value}, Exp: {self.exp_value})"


class PreySelector:
    """Main class for prey creature selection automation."""

    def __init__(self, creatures_db_path: str = "creatures_database.json",
                 config_path: str = "config.json"):
        """Initialize the PreySelector with database and configuration."""
        self.creatures_db = self._load_creatures(creatures_db_path)
        self.config = self._load_config(config_path)

    def _load_creatures(self, path: str) -> Dict[str, Creature]:
        """Load creatures database from JSON file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            creatures = {}
            for creature_data in data['creatures']:
                creature = Creature(**creature_data)
                creatures[creature.name.lower()] = creature
            
            return creatures
        except FileNotFoundError:
            print(f"Error: Creatures database file '{path}' not found.")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in creatures database: {e}")
            sys.exit(1)

    def _load_config(self, path: str) -> Dict:
        """Load configuration from JSON file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: Configuration file '{path}' not found.")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in configuration: {e}")
            sys.exit(1)

    def get_creature_priority(self, creature_name: str) -> int:
        """Get priority for a creature."""
        creature = self.creatures_db.get(creature_name.lower())
        if creature:
            return creature.priority
        return 0

    def is_blacklisted(self, creature_name: str) -> bool:
        """Check if a creature is in the blacklist."""
        blacklist = [name.lower() for name in self.config.get('blacklist', [])]
        return creature_name.lower() in blacklist

    def is_preferred(self, creature_name: str) -> bool:
        """Check if a creature is in the preferred list."""
        preferred = [name.lower() for name in self.config.get('preferred_creatures', [])]
        return creature_name.lower() in preferred

    def select_best_creature(self, available_creatures: List[str]) -> Optional[str]:
        """
        Select the best creature from the available list based on configuration.
        
        Args:
            available_creatures: List of creature names available in the prey slot
            
        Returns:
            Name of the best creature to select, or None if none are suitable
        """
        if not available_creatures:
            return None

        # Filter out blacklisted creatures
        candidates = [c for c in available_creatures if not self.is_blacklisted(c)]
        
        if not candidates:
            print("Warning: All available creatures are blacklisted!")
            return None

        # First, check for preferred creatures
        for creature in candidates:
            if self.is_preferred(creature):
                print(f"✓ Found preferred creature: {creature}")
                return creature

        # If no preferred creature found, select by priority
        min_priority = self.config.get('min_priority', 0)
        suitable_creatures = []
        
        for creature_name in candidates:
            priority = self.get_creature_priority(creature_name)
            if priority >= min_priority:
                suitable_creatures.append((creature_name, priority))

        if not suitable_creatures:
            print(f"Warning: No creatures meet minimum priority threshold of {min_priority}")
            # Return the highest priority available, even if below threshold
            suitable_creatures = [(c, self.get_creature_priority(c)) for c in candidates]

        # Sort by priority (descending) and return the best one
        suitable_creatures.sort(key=lambda x: x[1], reverse=True)
        best_creature = suitable_creatures[0][0]
        best_priority = suitable_creatures[0][1]
        
        print(f"✓ Selected best creature: {best_creature} (Priority: {best_priority})")
        return best_creature

    def analyze_slot(self, slot_number: int, available_creatures: List[str]) -> Dict:
        """
        Analyze a prey slot and provide recommendations.
        
        Args:
            slot_number: The prey slot number (1-3)
            available_creatures: List of 9 creatures available in this slot
            
        Returns:
            Dictionary with analysis results and recommendation
        """
        print(f"\n{'='*60}")
        print(f"Analyzing Prey Slot {slot_number}")
        print(f"{'='*60}")
        print(f"Available creatures: {', '.join(available_creatures)}")
        
        best_choice = self.select_best_creature(available_creatures)
        
        # Analyze all creatures
        creature_info = []
        for creature_name in available_creatures:
            creature = self.creatures_db.get(creature_name.lower())
            if creature:
                is_pref = "★ PREFERRED" if self.is_preferred(creature_name) else ""
                is_black = "✗ BLACKLISTED" if self.is_blacklisted(creature_name) else ""
                status = is_pref or is_black or ""
                creature_info.append(f"  - {creature} {status}")
        
        print("\nCreature Details:")
        for info in creature_info:
            print(info)
        
        recommendation = {
            'slot': slot_number,
            'best_choice': best_choice,
            'should_reroll': best_choice is None or self.get_creature_priority(best_choice) < self.config.get('min_priority', 0),
            'available_creatures': available_creatures
        }
        
        if recommendation['should_reroll'] and self.config.get('auto_reroll', False):
            print(f"\n⟳ RECOMMENDATION: Reroll this slot (best priority: {self.get_creature_priority(best_choice) if best_choice else 0})")
        else:
            print(f"\n✓ RECOMMENDATION: Select '{best_choice}'")
        
        return recommendation

    def process_multiple_slots(self, slots_data: List[List[str]]) -> List[Dict]:
        """
        Process multiple prey slots at once.
        
        Args:
            slots_data: List of lists, each containing creatures for a slot
            
        Returns:
            List of recommendations for each slot
        """
        results = []
        for i, creatures in enumerate(slots_data, 1):
            result = self.analyze_slot(i, creatures)
            results.append(result)
        
        return results

    def export_recommendations(self, results: List[Dict], output_file: str):
        """Export recommendations to a JSON file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        print(f"\n✓ Recommendations exported to: {output_file}")


def main():
    """Main function to run the prey selector."""
    parser = argparse.ArgumentParser(
        description="Prey Creature Selection Automation for OTC",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a single slot
  python prey_selector.py --creatures "Demon,Dragon,Rat,Orc,Hydra,Medusa,Wyrm,Vampire,Hero"
  
  # Analyze multiple slots
  python prey_selector.py --slot1 "Demon,Dragon,Rat" --slot2 "Cobra,Asura,Skeleton" --slot3 "Ferumbras,Orc,Hydra"
  
  # Interactive mode
  python prey_selector.py --interactive
  
  # Export results to file
  python prey_selector.py --creatures "Demon,Dragon,Rat" --export results.json
        """
    )
    
    parser.add_argument('--creatures', type=str,
                        help='Comma-separated list of creatures for a single slot')
    parser.add_argument('--slot1', type=str,
                        help='Creatures for prey slot 1')
    parser.add_argument('--slot2', type=str,
                        help='Creatures for prey slot 2')
    parser.add_argument('--slot3', type=str,
                        help='Creatures for prey slot 3')
    parser.add_argument('--interactive', action='store_true',
                        help='Run in interactive mode')
    parser.add_argument('--export', type=str,
                        help='Export recommendations to JSON file')
    parser.add_argument('--creatures-db', type=str, default='creatures_database.json',
                        help='Path to creatures database JSON file')
    parser.add_argument('--config', type=str, default='config.json',
                        help='Path to configuration JSON file')
    
    args = parser.parse_args()
    
    # Initialize selector
    selector = PreySelector(args.creatures_db, args.config)
    
    print("\n" + "="*60)
    print("PREY CREATURE SELECTION AUTOMATION")
    print("="*60)
    
    results = []
    
    if args.interactive:
        # Interactive mode
        print("\nInteractive Mode - Enter creatures for each slot")
        print("(Enter 9 creature names separated by commas, or 'skip' to skip a slot)")
        
        for i in range(1, 4):
            user_input = input(f"\nSlot {i} creatures: ").strip()
            if user_input.lower() == 'skip':
                continue
            
            creatures = [c.strip() for c in user_input.split(',') if c.strip()]
            if creatures:
                result = selector.analyze_slot(i, creatures)
                results.append(result)
    
    elif args.slot1 or args.slot2 or args.slot3:
        # Multiple slots mode
        slots_data = []
        for slot_arg in [args.slot1, args.slot2, args.slot3]:
            if slot_arg:
                creatures = [c.strip() for c in slot_arg.split(',') if c.strip()]
                slots_data.append(creatures)
        
        results = selector.process_multiple_slots(slots_data)
    
    elif args.creatures:
        # Single slot mode
        creatures = [c.strip() for c in args.creatures.split(',') if c.strip()]
        result = selector.analyze_slot(1, creatures)
        results.append(result)
    
    else:
        parser.print_help()
        return
    
    # Export if requested
    if args.export and results:
        selector.export_recommendations(results, args.export)
    
    # Print summary
    if results:
        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}")
        for result in results:
            action = "REROLL" if result['should_reroll'] else f"SELECT '{result['best_choice']}'"
            print(f"Slot {result['slot']}: {action}")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
