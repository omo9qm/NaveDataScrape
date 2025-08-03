#!/usr/bin/env python3
"""
Church Discovery Runner
Simple script to discover Catholic churches in any state
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from generalized_discovery import GeneralizedChurchDiscovery
from state_config import get_available_states

def main():
    """Main function to run church discovery for any state"""
    
    print("🚀 GENERALIZED CHURCH DISCOVERY SYSTEM")
    print("=" * 50)
    
    # Show available states
    available_states = get_available_states()
    print(f"📋 Available states: {', '.join(available_states)}")
    
    # Get state from command line argument
    if len(sys.argv) > 1:
        state_code = sys.argv[1].lower()
    else:
        # Interactive selection
        print("\n🎯 Select a state to discover churches:")
        for i, state in enumerate(available_states, 1):
            print(f"   {i}. {state.title()}")
        
        try:
            choice = int(input(f"\nEnter choice (1-{len(available_states)}): "))
            if 1 <= choice <= len(available_states):
                state_code = available_states[choice - 1]
            else:
                print("❌ Invalid choice. Using Virginia as default.")
                state_code = 'virginia'
        except (ValueError, KeyboardInterrupt):
            print("\n❌ Invalid input. Using Virginia as default.")
            state_code = 'virginia'
    
    # Validate state
    if state_code not in available_states:
        print(f"❌ State '{state_code}' not found in available states.")
        print(f"Available states: {', '.join(available_states)}")
        return
    
    print(f"\n🎯 Discovering Catholic churches in {state_code.title()}...")
    
    try:
        # Initialize discovery for the specified state
        discovery = GeneralizedChurchDiscovery(state_code, use_claude=False)
        
        # Run discovery
        churches = discovery.discover_churches(max_workers=3)
        
        print(f"\n✅ Discovery complete for {discovery.state_config.name}!")
        print(f"📊 Found {len(churches)} Catholic churches")
        
        # Show regional breakdown
        regions = {}
        for church in churches:
            region = church.get('region', 'Unknown')
            regions[region] = regions.get(region, 0) + 1
        
        print(f"\n📈 Regional Breakdown:")
        for region, count in sorted(regions.items()):
            print(f"   {region}: {count} churches")
        
    except Exception as e:
        print(f"❌ Error during discovery: {e}")
        return

if __name__ == "__main__":
    main() 