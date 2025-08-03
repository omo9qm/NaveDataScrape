#!/usr/bin/env python3
"""
State Configuration Manager
Loads and manages state-specific configuration data
"""

import json
import os
from typing import Dict, List, Any

class StateConfig:
    def __init__(self, state_code: str):
        """
        Initialize state configuration
        
        Args:
            state_code (str): State code (e.g., 'virginia', 'pennsylvania')
        """
        self.state_code = state_code.lower()
        self.config = self._load_state_config()
        
        # Extract key configuration values
        self.name = self.config.get('name', '')
        self.abbreviation = self.config.get('abbreviation', '')
        self.center_coordinates = self.config.get('center_coordinates', {})
        self.postal_codes = self.config.get('postal_codes', [])
        self.regions = self.config.get('regions', {})
        
    def _load_state_config(self) -> Dict[str, Any]:
        """Load state configuration from JSON file"""
        
        # First try to load comprehensive configuration
        comprehensive_file = f"data/{self.state_code}_comprehensive_locations.json"
        if os.path.exists(comprehensive_file):
            print(f"📂 Loading comprehensive configuration from {comprehensive_file}")
            with open(comprehensive_file, 'r') as f:
                return json.load(f)
        
        # Fallback to basic state configs
        config_file = "data/state_configs.json"
        if os.path.exists(config_file):
            print(f"📂 Loading basic configuration from {config_file}")
            with open(config_file, 'r') as f:
                configs = json.load(f)
                return configs.get(self.state_code, {})
        
        # Default configuration if no file found
        print(f"⚠️ No configuration file found for {self.state_code}, using defaults")
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration for the state"""
        defaults = {
            'virginia': {
                'name': 'Virginia',
                'abbreviation': 'VA',
                'center_coordinates': {'lat': 37.7693, 'lng': -78.1700},
                'postal_codes': ['22', '23', '24'],
                'regions': {
                    'Northern Virginia': {'color': 'red', 'boundary': 'lat > 38.5'},
                    'Central Virginia': {'color': 'blue', 'boundary': 'default'},
                    'Eastern Virginia': {'color': 'green', 'boundary': 'lng > -77.5'},
                    'Western Virginia': {'color': 'purple', 'boundary': 'lng < -80.0'},
                    'Southwest Virginia': {'color': 'orange', 'boundary': 'lat < 37.0'}
                },
                'counties': [],
                'cities': [],
                'towns': [],
                'suburbs': [],
                'metro_areas': []
            },
            'pennsylvania': {
                'name': 'Pennsylvania',
                'abbreviation': 'PA',
                'center_coordinates': {'lat': 40.5908, 'lng': -77.2098},
                'postal_codes': ['15', '16', '17', '18', '19'],
                'regions': {
                    'Eastern Pennsylvania': {'color': 'red', 'boundary': 'lng > -77.0'},
                    'Central Pennsylvania': {'color': 'blue', 'boundary': 'lng > -79.0 and lng <= -77.0'},
                    'Western Pennsylvania': {'color': 'green', 'boundary': 'lng <= -79.0'},
                    'Northern Pennsylvania': {'color': 'purple', 'boundary': 'lat > 41.0'},
                    'Southern Pennsylvania': {'color': 'orange', 'boundary': 'lat < 40.0'}
                },
                'counties': [],
                'cities': [],
                'towns': [],
                'suburbs': [],
                'metro_areas': []
            }
        }
        
        return defaults.get(self.state_code, {})
    
    def get_locations(self) -> List[str]:
        """Get all locations for the state"""
        locations = []
        
        # Add counties
        locations.extend(self.config.get('counties', []))
        
        # Add cities
        locations.extend(self.config.get('cities', []))
        
        # Add towns
        locations.extend(self.config.get('towns', []))
        
        # Add suburbs
        locations.extend(self.config.get('suburbs', []))
        
        # Add metro areas
        locations.extend(self.config.get('metro_areas', []))
        
        return locations
    
    def get_counties(self) -> List[str]:
        """Get counties for the state"""
        return self.config.get('counties', [])
    
    def get_cities(self) -> List[str]:
        """Get cities for the state"""
        return self.config.get('cities', [])
    
    def get_towns(self) -> List[str]:
        """Get towns for the state"""
        return self.config.get('towns', [])
    
    def get_suburbs(self) -> List[str]:
        """Get suburbs for the state"""
        return self.config.get('suburbs', [])
    
    def get_metro_areas(self) -> List[str]:
        """Get metro areas for the state"""
        return self.config.get('metro_areas', [])
    
    def get_regions(self) -> Dict[str, Dict[str, str]]:
        """Get regions for the state"""
        return self.config.get('regions', {})
    
    def get_region_for_coordinates(self, lat: float, lng: float) -> str:
        """Determine region based on coordinates"""
        regions = self.get_regions()
        
        for region_name, region_config in regions.items():
            boundary = region_config.get('boundary', 'default')
            
            if boundary == 'default':
                continue
            
            # Simple boundary evaluation
            if boundary.startswith('lat >') and lat > float(boundary.split('>')[1].strip()):
                return region_name
            elif boundary.startswith('lat <') and lat < float(boundary.split('<')[1].strip()):
                return region_name
            elif boundary.startswith('lng >') and lng > float(boundary.split('>')[1].strip()):
                return region_name
            elif boundary.startswith('lng <') and lng < float(boundary.split('<')[1].strip()):
                return region_name
            elif 'and' in boundary:
                # Handle compound boundaries like "lng > -77.0 and lng <= -79.0"
                parts = boundary.split('and')
                conditions_met = 0
                
                for part in parts:
                    part = part.strip()
                    if part.startswith('lat >') and lat > float(part.split('>')[1].strip()):
                        conditions_met += 1
                    elif part.startswith('lat <') and lat < float(part.split('<')[1].strip()):
                        conditions_met += 1
                    elif part.startswith('lng >') and lng > float(part.split('>')[1].strip()):
                        conditions_met += 1
                    elif part.startswith('lng <') and lng < float(part.split('<')[1].strip()):
                        conditions_met += 1
                    elif '>=' in part and '<=' in part:
                        # Handle ranges like "lat > 35.0 and lat <= 38.0"
                        if 'lat' in part:
                            if '>=' in part:
                                min_lat = float(part.split('>=')[1].split()[0])
                                if lat >= min_lat:
                                    conditions_met += 1
                            elif '<=' in part:
                                max_lat = float(part.split('<=')[1].split()[0])
                                if lat <= max_lat:
                                    conditions_met += 1
                        elif 'lng' in part:
                            if '>=' in part:
                                min_lng = float(part.split('>=')[1].split()[0])
                                if lng >= min_lng:
                                    conditions_met += 1
                            elif '<=' in part:
                                max_lng = float(part.split('<=')[1].split()[0])
                                if lng <= max_lng:
                                    conditions_met += 1
                
                if conditions_met == len(parts):
                    return region_name
        
        # Return default region if no specific region matches
        return list(regions.keys())[0] if regions else 'Unknown'
    
    def is_in_state(self, address: str) -> bool:
        """Check if an address is in the target state"""
        if not address:
            return False
        
        address_lower = address.lower()
        state_indicators = self.config.get('state_indicators', [])
        
        for indicator in state_indicators:
            if indicator.lower() in address_lower:
                return True
        
        return False
    
    def get_location_count(self) -> Dict[str, int]:
        """Get count of different location types"""
        return {
            'counties': len(self.get_counties()),
            'cities': len(self.get_cities()),
            'towns': len(self.get_towns()),
            'suburbs': len(self.get_suburbs()),
            'metro_areas': len(self.get_metro_areas()),
            'total': len(self.get_locations())
        }
    
    def print_summary(self):
        """Print a summary of the state configuration"""
        print(f"\n📊 STATE CONFIGURATION SUMMARY: {self.name.upper()}")
        print("=" * 50)
        print(f"State: {self.name} ({self.abbreviation})")
        print(f"Center: {self.center_coordinates}")
        print(f"Postal Codes: {', '.join(self.postal_codes)}")
        print(f"Regions: {len(self.regions)}")
        
        location_counts = self.get_location_count()
        print(f"\nLocations:")
        print(f"  Counties: {location_counts['counties']}")
        print(f"  Cities: {location_counts['cities']}")
        print(f"  Towns: {location_counts['towns']}")
        print(f"  Suburbs: {location_counts['suburbs']}")
        print(f"  Metro Areas: {location_counts['metro_areas']}")
        print(f"  Total: {location_counts['total']}")
        
        print(f"\nRegions:")
        for region_name, region_config in self.regions.items():
            color = region_config.get('color', 'unknown')
            print(f"  {region_name}: {color}")

def main():
    """Test the StateConfig class"""
    print("🧪 TESTING STATE CONFIGURATION")
    print("=" * 40)
    
    # Test Virginia
    print("\n1. Testing Virginia configuration:")
    va_config = StateConfig('virginia')
    va_config.print_summary()
    
    # Test Pennsylvania
    print("\n2. Testing Pennsylvania configuration:")
    pa_config = StateConfig('pennsylvania')
    pa_config.print_summary()

if __name__ == "__main__":
    main() 