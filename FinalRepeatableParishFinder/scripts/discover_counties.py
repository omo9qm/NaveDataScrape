#!/usr/bin/env python3
"""
County Discovery Script
Discovers all counties and independent cities for each state
"""

import os
import sys
import json
import time
from datetime import datetime
import googlemaps
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class CountyDiscovery:
    def __init__(self):
        """Initialize county discovery"""
        api_key = os.getenv('GOOGLE_MAPS_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY environment variable is required")
        self.gmaps = googlemaps.Client(key=api_key)
        
        # Create data directory
        os.makedirs('data', exist_ok=True)
        
    def discover_state_counties(self, state_code, state_name, center_coords):
        """
        Discover counties and independent cities for a state
        
        Args:
            state_code (str): State code (e.g., 'alabama')
            state_name (str): State name (e.g., 'Alabama')
            center_coords (dict): State center coordinates
            
        Returns:
            dict: State configuration with counties and cities
        """
        print(f"🔍 Discovering counties for {state_name}")
        
        counties = []
        independent_cities = []
        
        # Search for counties
        try:
            # Search for counties in the state
            places_result = self.gmaps.places(
                f"counties in {state_name}",
                location=center_coords,
                radius=500000,  # Large radius to cover the state
                type='administrative_area_level_2'
            )
            
            for place in places_result.get('results', []):
                name = place.get('name', '')
                if name and 'county' in name.lower():
                    # Clean up county name
                    county_name = name.replace(' County', '').replace(' county', '')
                    counties.append(county_name)
                    print(f"  ✅ Found county: {county_name}")
            
            # Search for independent cities
            places_result = self.gmaps.places(
                f"independent cities in {state_name}",
                location=center_coords,
                radius=500000,
                type='locality'
            )
            
            for place in places_result.get('results', []):
                name = place.get('name', '')
                if name and name not in counties:
                    independent_cities.append(name)
                    print(f"  ✅ Found independent city: {name}")
            
            # Rate limiting
            time.sleep(1)
            
        except Exception as e:
            print(f"❌ Error discovering counties for {state_name}: {e}")
        
        # Create state configuration
        config = {
            "name": state_name,
            "abbreviation": state_code.upper()[:2],
            "center_coordinates": center_coords,
            "state_indicators": [
                f", {state_code.lower()}", f", {state_name.lower()}", 
                f" {state_code.lower()} ", f" {state_name.lower()} ",
                f"{state_code.lower()},", f"{state_name.lower()},",
                f"{state_code.lower()}.", f"{state_name.lower()}."
            ],
            "counties": counties,
            "independent_cities": independent_cities
        }
        
        print(f"📊 {state_name}: {len(counties)} counties, {len(independent_cities)} independent cities")
        return config
    
    def discover_all_states(self):
        """Discover counties for all 50 states"""
        
        # First 10 US states alphabetically with their coordinates
        states = {
            'alabama': {'name': 'Alabama', 'coords': {'lat': 32.3182, 'lng': -86.9023}},
            'alaska': {'name': 'Alaska', 'coords': {'lat': 63.5887, 'lng': -154.4931}},
            'arizona': {'name': 'Arizona', 'coords': {'lat': 33.7298, 'lng': -111.4312}},
            'arkansas': {'name': 'Arkansas', 'coords': {'lat': 34.9697, 'lng': -92.3731}},
            'california': {'name': 'California', 'coords': {'lat': 36.7783, 'lng': -119.4179}},
            'colorado': {'name': 'Colorado', 'coords': {'lat': 39.5501, 'lng': -105.7821}},
            'connecticut': {'name': 'Connecticut', 'coords': {'lat': 41.6032, 'lng': -73.0877}},
            'delaware': {'name': 'Delaware', 'coords': {'lat': 38.9108, 'lng': -75.5277}},
            'florida': {'name': 'Florida', 'coords': {'lat': 27.6648, 'lng': -81.5158}},
            'georgia': {'name': 'Georgia', 'coords': {'lat': 32.1656, 'lng': -82.9001}}
        }
        
        all_configs = {}
        
        print("🗺️ COUNTY DISCOVERY FOR FIRST 10 STATES (ALPHABETICAL)")
        print("=" * 50)
        
        for state_code, state_info in states.items():
            config = self.discover_state_counties(
                state_code, 
                state_info['name'], 
                state_info['coords']
            )
            all_configs[state_code] = config
            
            # Save individual state config
            with open(f'data/{state_code}_config.json', 'w') as f:
                json.dump(config, f, indent=2)
            
            # Rate limiting between states
            time.sleep(2)
        
        # Save complete config
        with open('data/complete_state_configs.json', 'w') as f:
            json.dump(all_configs, f, indent=2)
        
        print(f"\n✅ County discovery complete!")
        print(f"📁 Configs saved to: data/complete_state_configs.json")
        
        return all_configs

def main():
    """Main function"""
    discovery = CountyDiscovery()
    discovery.discover_all_states()

if __name__ == "__main__":
    main() 