#!/usr/bin/env python3
"""
State Location Discoverer
Uses Google Geocoding API to discover cities, towns, and counties in each state
"""

import os
import json
import time
import googlemaps
from dotenv import load_dotenv
from collections import defaultdict

# Load environment variables
load_dotenv()

class StateLocationDiscoverer:
    def __init__(self):
        """Initialize the location discoverer"""
        api_key = os.getenv('GOOGLE_MAPS_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY environment variable is required")
        
        self.gmaps = googlemaps.Client(key=api_key)
        
    def discover_state_locations(self, state_name, state_abbreviation):
        """
        Discover cities, towns, and counties in a state
        
        Args:
            state_name (str): Full state name (e.g., "Pennsylvania")
            state_abbreviation (str): State abbreviation (e.g., "PA")
            
        Returns:
            dict: Dictionary with counties, cities, and towns
        """
        print(f"🔍 Discovering locations in {state_name}...")
        
        locations = {
            'counties': set(),
            'cities': set(),
            'towns': set(),
            'major_suburbs': set()
        }
        
        # Search strategies for different location types
        search_queries = [
            # Counties
            f"counties in {state_name}",
            f"{state_abbreviation} counties",
            
            # Major cities
            f"major cities in {state_name}",
            f"largest cities in {state_name}",
            f"cities in {state_name}",
            
            # Towns and suburbs
            f"towns in {state_name}",
            f"suburbs in {state_name}",
            f"incorporated places in {state_name}",
            
            # Specific regions
            f"Philadelphia suburbs",
            f"Pittsburgh suburbs",
            f"metro areas in {state_name}",
            
            # Catholic-specific searches
            f"Catholic churches in {state_name}",
            f"parishes in {state_name}"
        ]
        
        for query in search_queries:
            print(f"  Searching: {query}")
            try:
                # Use Places API to find locations
                places_result = self.gmaps.places(query)
                
                for place in places_result.get('results', []):
                    location_name = place.get('name', '')
                    address_components = place.get('address_components', [])
                    
                    # Extract location type and name
                    location_info = self._extract_location_info(address_components, location_name)
                    
                    if location_info:
                        location_type = location_info['type']
                        name = location_info['name']
                        
                        if location_type == 'county':
                            locations['counties'].add(name)
                        elif location_type == 'city':
                            locations['cities'].add(name)
                        elif location_type == 'town':
                            locations['towns'].add(name)
                        elif location_type == 'suburb':
                            locations['major_suburbs'].add(name)
                
                # Rate limiting
                time.sleep(0.5)
                
            except Exception as e:
                print(f"    Error searching '{query}': {e}")
                continue
        
        # Convert sets to sorted lists
        result = {
            'counties': sorted(list(locations['counties'])),
            'cities': sorted(list(locations['cities'])),
            'towns': sorted(list(locations['towns'])),
            'major_suburbs': sorted(list(locations['major_suburbs']))
        }
        
        print(f"✅ Found {len(result['counties'])} counties, {len(result['cities'])} cities, {len(result['towns'])} towns, {len(result['major_suburbs'])} suburbs")
        
        return result
    
    def _extract_location_info(self, address_components, place_name):
        """Extract location type and name from address components"""
        location_types = {
            'administrative_area_level_2': 'county',
            'locality': 'city',
            'sublocality': 'suburb',
            'administrative_area_level_3': 'town'
        }
        
        for component in address_components:
            types = component.get('types', [])
            name = component.get('long_name', '')
            
            for google_type, our_type in location_types.items():
                if google_type in types and name:
                    return {
                        'type': our_type,
                        'name': name
                    }
        
        # Fallback: try to determine type from place name
        if 'county' in place_name.lower():
            return {'type': 'county', 'name': place_name.replace(' County', '').replace(' county', '')}
        elif 'city' in place_name.lower():
            return {'type': 'city', 'name': place_name.replace(' City', '').replace(' city', '')}
        elif 'town' in place_name.lower():
            return {'type': 'town', 'name': place_name.replace(' Town', '').replace(' town', '')}
        
        return None
    
    def discover_catholic_locations(self, state_name, state_abbreviation):
        """
        Discover locations by searching for Catholic churches specifically
        
        Args:
            state_name (str): Full state name
            state_abbreviation (str): State abbreviation
            
        Returns:
            dict: Dictionary with locations found via Catholic church searches
        """
        print(f"⛪ Discovering locations via Catholic church searches in {state_name}...")
        
        locations = {
            'counties': set(),
            'cities': set(),
            'towns': set(),
            'major_suburbs': set()
        }
        
        # Search for Catholic churches in different areas
        search_queries = [
            f"Catholic church {state_name}",
            f"Roman Catholic church {state_name}",
            f"parish {state_name}",
            f"diocese {state_name}",
            f"cathedral {state_name}",
            f"basilica {state_name}"
        ]
        
        for query in search_queries:
            print(f"  Searching: {query}")
            try:
                places_result = self.gmaps.places(query)
                
                for place in places_result.get('results', []):
                    location_name = place.get('name', '')
                    address_components = place.get('address_components', [])
                    
                    # Extract location info
                    location_info = self._extract_location_info(address_components, location_name)
                    
                    if location_info:
                        location_type = location_info['type']
                        name = location_info['name']
                        
                        if location_type == 'county':
                            locations['counties'].add(name)
                        elif location_type == 'city':
                            locations['cities'].add(name)
                        elif location_type == 'town':
                            locations['towns'].add(name)
                        elif location_type == 'suburb':
                            locations['major_suburbs'].add(name)
                
                time.sleep(0.5)
                
            except Exception as e:
                print(f"    Error searching '{query}': {e}")
                continue
        
        # Convert sets to sorted lists
        result = {
            'counties': sorted(list(locations['counties'])),
            'cities': sorted(list(locations['cities'])),
            'towns': sorted(list(locations['towns'])),
            'major_suburbs': sorted(list(locations['major_suburbs']))
        }
        
        print(f"✅ Found {len(result['counties'])} counties, {len(result['cities'])} cities, {len(result['towns'])} towns, {len(result['major_suburbs'])} suburbs via Catholic searches")
        
        return result
    
    def generate_state_config(self, state_name, state_abbreviation, center_coordinates, postal_codes, regions):
        """
        Generate a complete state configuration with discovered locations
        
        Args:
            state_name (str): Full state name
            state_abbreviation (str): State abbreviation
            center_coordinates (dict): State center coordinates
            postal_codes (list): State postal codes
            regions (dict): State regions configuration
            
        Returns:
            dict: Complete state configuration
        """
        print(f"🏗️ Generating configuration for {state_name}...")
        
        # Discover locations
        general_locations = self.discover_state_locations(state_name, state_abbreviation)
        catholic_locations = self.discover_catholic_locations(state_name, state_abbreviation)
        
        # Combine and deduplicate locations
        combined_locations = {
            'counties': list(set(general_locations['counties'] + catholic_locations['counties'])),
            'cities': list(set(general_locations['cities'] + catholic_locations['cities'])),
            'towns': list(set(general_locations['towns'] + catholic_locations['towns'])),
            'major_suburbs': list(set(general_locations['major_suburbs'] + catholic_locations['major_suburbs']))
        }
        
        # Create state configuration
        state_config = {
            "name": state_name,
            "abbreviation": state_abbreviation,
            "center_coordinates": center_coordinates,
            "postal_codes": postal_codes,
            "state_indicators": [
                f", {state_abbreviation.lower()}", f", {state_name.lower()}", 
                f" {state_abbreviation.lower()} ", f" {state_name.lower()} ",
                f"{state_abbreviation.lower()},", f"{state_name.lower()},",
                f"{state_abbreviation.lower()}.", f"{state_name.lower()}."
            ],
            "regions": regions,
            "counties": sorted(combined_locations['counties']),
            "cities": sorted(combined_locations['cities']),
            "towns": sorted(combined_locations['towns']),
            "major_suburbs": sorted(combined_locations['major_suburbs'])
        }
        
        print(f"✅ Generated configuration with {len(state_config['counties'])} counties, {len(state_config['cities'])} cities, {len(state_config['towns'])} towns, {len(state_config['major_suburbs'])} suburbs")
        
        return state_config

def main():
    """Main function to discover locations for all states"""
    
    discoverer = StateLocationDiscoverer()
    
    # State configurations to update
    states = {
        "pennsylvania": {
            "name": "Pennsylvania",
            "abbreviation": "PA",
            "center_coordinates": {"lat": 40.5908, "lng": -77.2098},
            "postal_codes": ["15", "16", "17", "18", "19"],
            "regions": {
                "Eastern Pennsylvania": {"color": "red", "boundary": "lng > -77.0"},
                "Central Pennsylvania": {"color": "blue", "boundary": "lng > -79.0 and lng <= -77.0"},
                "Western Pennsylvania": {"color": "green", "boundary": "lng <= -79.0"},
                "Northern Pennsylvania": {"color": "purple", "boundary": "lat > 41.0"},
                "Southern Pennsylvania": {"color": "orange", "boundary": "lat < 40.0"}
            }
        },
        "virginia": {
            "name": "Virginia", 
            "abbreviation": "VA",
            "center_coordinates": {"lat": 37.7693, "lng": -78.1700},
            "postal_codes": ["22", "23", "24"],
            "regions": {
                "Northern Virginia": {"color": "red", "boundary": "lat > 38.5"},
                "Central Virginia": {"color": "blue", "boundary": "default"},
                "Eastern Virginia": {"color": "green", "boundary": "lng > -77.5"},
                "Western Virginia": {"color": "purple", "boundary": "lng < -80.0"},
                "Southwest Virginia": {"color": "orange", "boundary": "lat < 37.0"}
            }
        }
    }
    
    updated_configs = {}
    
    for state_code, state_info in states.items():
        print(f"\n{'='*60}")
        print(f"DISCOVERING LOCATIONS FOR {state_info['name'].upper()}")
        print(f"{'='*60}")
        
        config = discoverer.generate_state_config(
            state_info['name'],
            state_info['abbreviation'], 
            state_info['center_coordinates'],
            state_info['postal_codes'],
            state_info['regions']
        )
        
        updated_configs[state_code] = config
        
        # Save individual state config
        output_file = f"data/{state_code}_discovered_locations.json"
        os.makedirs('data', exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"💾 Saved {state_code} configuration to {output_file}")
    
    # Save complete updated configuration
    output_file = "data/state_configs_updated.json"
    with open(output_file, 'w') as f:
        json.dump(updated_configs, f, indent=2)
    
    print(f"\n🎉 Complete! Updated configurations saved to {output_file}")

if __name__ == "__main__":
    main() 