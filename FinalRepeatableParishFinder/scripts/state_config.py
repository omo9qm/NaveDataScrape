#!/usr/bin/env python3
"""
State Configuration Loader
Loads state-specific data for church discovery and mapping
"""

import json
import os
from typing import Dict, List, Tuple, Optional

class StateConfig:
    """Manages state-specific configuration data"""
    
    def __init__(self, state_code: str):
        """
        Initialize state configuration
        
        Args:
            state_code (str): State code (e.g., 'virginia', 'california', 'texas')
        """
        self.state_code = state_code.lower()
        self.config = self._load_state_config()
        
        if not self.config:
            raise ValueError(f"State configuration not found for: {state_code}")
    
    def _load_state_config(self) -> Dict:
        """Load state configuration from JSON file"""
        # First try individual state config file (highest priority)
        individual_config_path = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'data', 
            f'{self.state_code}_config.json'
        )
        
        if os.path.exists(individual_config_path):
            try:
                with open(individual_config_path, 'r') as f:
                    return json.load(f)
            except (FileNotFoundError, json.JSONDecodeError) as e:
                print(f"⚠️ Error loading individual config {individual_config_path}: {e}")
        
        # Try the complete state configs (from our county discovery)
        config_path = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'data', 
            'complete_state_configs.json'
        )
        
        # Fallback to comprehensive config
        if not os.path.exists(config_path):
            config_path = os.path.join(
                os.path.dirname(__file__), 
                '..', 
                'data', 
                'all_states_config.json'
            )
        
        # Fallback to original config if comprehensive doesn't exist
        if not os.path.exists(config_path):
            config_path = os.path.join(
                os.path.dirname(__file__), 
                '..', 
                'data', 
                'state_configs.json'
            )
        
        try:
            with open(config_path, 'r') as f:
                all_configs = json.load(f)
                return all_configs.get(self.state_code, {})
        except FileNotFoundError:
            print(f"⚠️ Configuration file not found: {config_path}")
            return {}
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON in configuration file: {config_path}")
            return {}
    
    @property
    def name(self) -> str:
        """Get state name"""
        return self.config.get('name', self.state_code.title())
    
    @property
    def abbreviation(self) -> str:
        """Get state abbreviation"""
        return self.config.get('abbreviation', self.state_code.upper()[:2])
    
    @property
    def center_coordinates(self) -> Dict[str, float]:
        """Get state center coordinates"""
        return self.config.get('center_coordinates', {'lat': 0, 'lng': 0})
    
    @property
    def postal_codes(self) -> List[str]:
        """Get state postal code prefixes"""
        return self.config.get('postal_codes', [])
    
    @property
    def state_indicators(self) -> List[str]:
        """Get state address indicators"""
        return self.config.get('state_indicators', [])
    
    @property
    def regions(self) -> Dict:
        """Get state regions configuration"""
        return self.config.get('regions', {})
    
    @property
    def counties(self) -> List[str]:
        """Get state counties list"""
        return self.config.get('counties', [])
    
    @property
    def independent_cities(self) -> List[str]:
        """Get state independent cities list"""
        return self.config.get('independent_cities', [])
    
    def get_locations(self) -> Tuple[List[str], List[str]]:
        """Get counties and independent cities"""
        return self.counties, self.independent_cities
    
    def is_in_state(self, address: str) -> bool:
        """
        Check if an address is in this state
        
        Args:
            address (str): Address to check
            
        Returns:
            bool: True if address is in this state
        """
        if not address:
            return False
        
        address_lower = address.lower()
        
        # Check for state indicators
        for indicator in self.state_indicators:
            if indicator in address_lower:
                return True
        
        # Check for state postal codes
        import re
        for postal_code in self.postal_codes:
            zip_pattern = rf'\b{postal_code}\d{{3}}\b'
            if re.search(zip_pattern, address):
                return True
        
        return False
    
    def get_region_for_coordinates(self, lat: float, lng: float) -> str:
        """
        Determine region for given coordinates
        
        Args:
            lat (float): Latitude
            lng (float): Longitude
            
        Returns:
            str: Region name
        """
        for region_name, region_config in self.regions.items():
            boundary = region_config.get('boundary', 'default')
            
            if boundary == 'default':
                continue
            
            # Simple boundary evaluation (can be enhanced)
            try:
                if eval(boundary, {'lat': lat, 'lng': lng}):
                    return region_name
            except:
                continue
        
        # Return first region as default
        return list(self.regions.keys())[0] if self.regions else 'Unknown'
    
    def get_region_color(self, region_name: str) -> str:
        """Get color for a region"""
        return self.regions.get(region_name, {}).get('color', 'gray')
    
    def get_geocode_query(self, location_name: str, location_type: str) -> str:
        """Get geocode query string for location"""
        return f"{location_name} {location_type}, {self.abbreviation}, USA"
    
    def get_fallback_query(self, location_name: str) -> str:
        """Get fallback query with state name"""
        return f"catholic church in {location_name.lower()} {self.name.lower()}"

def get_available_states() -> List[str]:
    """Get list of available states"""
    config_path = os.path.join(
        os.path.dirname(__file__), 
        '..', 
        'data', 
        'state_configs.json'
    )
    
    try:
        with open(config_path, 'r') as f:
            all_configs = json.load(f)
            return list(all_configs.keys())
    except:
        return []

def create_state_config(state_code: str) -> StateConfig:
    """Factory function to create state configuration"""
    return StateConfig(state_code) 