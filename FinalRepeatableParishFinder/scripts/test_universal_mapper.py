#!/usr/bin/env python3
"""
Test script for the Universal Church Mapper
Demonstrates how to use the mapper with Virginia data
"""

import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from universal_church_mapper import UniversalChurchMapper

def main():
    """Test the universal mapper with Virginia data"""
    
    # Path to the Virginia church data
    virginia_data_path = "output/virginia_churches_discovered_20250802_103931.json"
    
    print("🧪 TESTING UNIVERSAL CHURCH MAPPER")
    print("=" * 50)
    
    # Create mapper instance
    mapper = UniversalChurchMapper()
    
    # Check if file exists
    if not os.path.exists(virginia_data_path):
        print(f"❌ File not found: {virginia_data_path}")
        print("Please make sure the Virginia church data file exists.")
        return
    
    # Create the map
    print(f"📂 Loading Virginia church data...")
    output_file = mapper.map_from_file(virginia_data_path)
    
    if output_file:
        print(f"\n🎉 SUCCESS! Virginia Catholic Churches Map Created")
        print(f"📁 Map file: {output_file}")
        print(f"🌐 Open this file in your web browser to view the interactive map")
        
        # Show how to use for other states
        print(f"\n🔧 HOW TO USE FOR OTHER STATES:")
        print(f"1. Run your church discovery script for a new state")
        print(f"2. Use the universal mapper:")
        print(f"   python src/universal_church_mapper.py <state_churches.json>")
        print(f"3. The mapper will automatically detect the state and configure the map")
        
        print(f"\n📋 SUPPORTED STATES:")
        supported_states = list(mapper.state_configs.keys())
        for state in supported_states:
            print(f"  - {state.title()}")
        print(f"  - Plus automatic configuration for any other state")
        
    else:
        print("❌ Failed to create map")

if __name__ == "__main__":
    main() 