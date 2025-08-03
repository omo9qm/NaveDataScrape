#!/usr/bin/env python3
"""
Quick Map Example
Shows how to use the Universal Church Mapper for any state
"""

import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from universal_church_mapper import UniversalChurchMapper

def create_map_for_state(church_data_file, output_name=None):
    """
    Create a map for any state's church data
    
    Args:
        church_data_file (str): Path to the church data JSON file
        output_name (str): Optional custom output filename
    """
    
    print(f"🗺️  Creating map from: {church_data_file}")
    
    # Create mapper
    mapper = UniversalChurchMapper()
    
    # Generate map
    result = mapper.map_from_file(church_data_file, output_name)
    
    if result:
        print(f"✅ Map created successfully: {result}")
        return result
    else:
        print("❌ Failed to create map")
        return None

def main():
    """Example usage"""
    
    # Example 1: Virginia (using the data you provided)
    virginia_file = "output/virginia_churches_discovered_20250802_103931.json"
    
    if os.path.exists(virginia_file):
        print("📋 EXAMPLE 1: Virginia Catholic Churches")
        print("-" * 40)
        create_map_for_state(virginia_file, "virginia_catholic_map.html")
        print()
    
    # Example 2: How to use for other states
    print("📋 EXAMPLE 2: For Any Other State")
    print("-" * 40)
    print("Just run your church discovery script for a new state, then:")
    print()
    print("Option A: Command line")
    print("  python src/universal_church_mapper.py pennsylvania_churches.json")
    print()
    print("Option B: In your code")
    print("  from src.universal_church_mapper import UniversalChurchMapper")
    print("  mapper = UniversalChurchMapper()")
    print("  mapper.map_from_file('pennsylvania_churches.json')")
    print()
    
    # Example 3: Show supported states
    mapper = UniversalChurchMapper()
    print("📋 SUPPORTED STATES (with custom configurations):")
    print("-" * 40)
    for state, config in mapper.state_configs.items():
        regions = len(config['regions'])
        print(f"  {state.title()}: {regions} regions configured")
    print("  Any other state: Automatic configuration")
    print()
    
    print("🎯 KEY FEATURES:")
    print("-" * 40)
    print("✅ Automatic state detection and configuration")
    print("✅ Regional color coding")
    print("✅ Interactive popups with church details")
    print("✅ Statistics panel")
    print("✅ Multiple map tile options")
    print("✅ Fullscreen and minimap support")
    print("✅ Works with any state's church data")

if __name__ == "__main__":
    main() 