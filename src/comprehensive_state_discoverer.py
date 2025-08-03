#!/usr/bin/env python3
"""
Comprehensive State Location Discoverer - Pennsylvania Focus
Discovers cities, towns, counties, and suburbs for Pennsylvania with progress tracking
"""

import os
import json
import time
import requests
import googlemaps
from dotenv import load_dotenv
from collections import defaultdict
import re
from tqdm import tqdm

# Load environment variables
load_dotenv()

class ComprehensiveStateDiscoverer:
    def __init__(self):
        """Initialize the comprehensive discoverer"""
        api_key = os.getenv('GOOGLE_MAPS_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY environment variable is required")
        
        self.gmaps = googlemaps.Client(key=api_key)
        
        # US Census Bureau API for official data
        self.census_base_url = "https://api.census.gov/data/2020/dec/pl"
        
    def get_census_locations(self, state_fips):
        """
        Get official county and city data from US Census Bureau
        
        Args:
            state_fips (str): State FIPS code
            
        Returns:
            dict: Census data for counties and cities
        """
        print(f"📊 Getting Census data for Pennsylvania (FIPS {state_fips})...")
        
        locations = {
            'counties': set(),
            'cities': set(),
            'places': set()
        }
        
        try:
            # Get counties
            county_url = f"{self.census_base_url}?get=NAME&for=county:*&in=state:{state_fips}"
            county_response = requests.get(county_url, timeout=30)
            
            if county_response.status_code == 200:
                county_data = county_response.json()
                for row in county_data[1:]:  # Skip header
                    county_name = row[0].split(',')[0].strip()
                    locations['counties'].add(county_name)
            
            # Get incorporated places (cities, towns, villages)
            place_url = f"{self.census_base_url}?get=NAME&for=place:*&in=state:{state_fips}"
            place_response = requests.get(place_url, timeout=30)
            
            if place_response.status_code == 200:
                place_data = place_response.json()
                for row in place_data[1:]:  # Skip header
                    place_name = row[0].split(',')[0].strip()
                    locations['places'].add(place_name)
            
            print(f"✅ Census data: {len(locations['counties'])} counties, {len(locations['places'])} places")
            
        except Exception as e:
            print(f"⚠️ Census API error: {e}")
        
        return locations
    
    def get_google_locations(self, state_name, state_abbreviation):
        """
        Get locations using Google Places API with comprehensive search strategies
        
        Args:
            state_name (str): Full state name
            state_abbreviation (str): State abbreviation
            
        Returns:
            dict: Google-discovered locations
        """
        print(f"🔍 Getting Google Places data for {state_name}...")
        
        locations = {
            'counties': set(),
            'cities': set(),
            'towns': set(),
            'suburbs': set(),
            'metro_areas': set()
        }
        
        # Comprehensive search strategies for Pennsylvania
        search_queries = [
            # Administrative divisions
            f"counties in {state_name}",
            f"{state_abbreviation} counties",
            f"administrative divisions {state_name}",
            
            # Major population centers
            f"largest cities in {state_name}",
            f"major cities in {state_name}",
            f"metropolitan areas in {state_name}",
            f"urban areas in {state_name}",
            
            # Municipalities
            f"incorporated places in {state_name}",
            f"municipalities in {state_name}",
            f"towns in {state_name}",
            f"villages in {state_name}",
            
            # Suburban areas
            f"suburbs in {state_name}",
            f"suburban areas in {state_name}",
            f"bedroom communities in {state_name}",
            
            # Religious institutions (to find Catholic areas)
            f"Catholic churches in {state_name}",
            f"Roman Catholic parishes in {state_name}",
            f"dioceses in {state_name}",
            f"cathedrals in {state_name}",
            
            # Economic centers
            f"business districts in {state_name}",
            f"commercial centers in {state_name}",
            f"shopping districts in {state_name}",
            
            # Educational centers
            f"college towns in {state_name}",
            f"university cities in {state_name}",
            f"educational institutions in {state_name}",
            
            # Transportation hubs
            f"transportation hubs in {state_name}",
            f"airport cities in {state_name}",
            f"railway towns in {state_name}"
        ]
        
        # Add Pennsylvania-specific queries
        pa_specific_queries = [
            "Philadelphia suburbs",
            "Pittsburgh suburbs", 
            "Pennsylvania Dutch country",
            "Amish country Pennsylvania",
            "Pennsylvania coal region",
            "Pennsylvania steel towns",
            "Pennsylvania college towns",
            "Pennsylvania mountain towns",
            "Pennsylvania river towns",
            "Pennsylvania boroughs"
        ]
        
        search_queries.extend(pa_specific_queries)
        
        print(f"🔍 Processing {len(search_queries)} search queries...")
        
        for query in tqdm(search_queries, desc="Searching Google Places"):
            try:
                places_result = self.gmaps.places(query)
                
                for place in places_result.get('results', []):
                    location_info = self._extract_google_location_info(place)
                    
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
                            locations['suburbs'].add(name)
                        elif location_type == 'metro':
                            locations['metro_areas'].add(name)
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"    Error searching '{query}': {e}")
                continue
        
        print(f"✅ Google data: {len(locations['counties'])} counties, {len(locations['cities'])} cities, {len(locations['towns'])} towns, {len(locations['suburbs'])} suburbs")
        
        return locations
    
    def _extract_google_location_info(self, place):
        """Extract location type and name from Google Places result"""
        location_name = place.get('name', '')
        address_components = place.get('address_components', [])
        
        # Google Places API location type mapping
        location_types = {
            'administrative_area_level_2': 'county',
            'locality': 'city',
            'sublocality': 'suburb',
            'administrative_area_level_3': 'town',
            'neighborhood': 'suburb'
        }
        
        # Check address components first
        for component in address_components:
            types = component.get('types', [])
            name = component.get('long_name', '')
            
            for google_type, our_type in location_types.items():
                if google_type in types and name:
                    return {
                        'type': our_type,
                        'name': name
                    }
        
        # Fallback: analyze place name
        name_lower = location_name.lower()
        
        if 'county' in name_lower:
            return {
                'type': 'county',
                'name': re.sub(r'\s*county\s*', '', location_name, flags=re.IGNORECASE).strip()
            }
        elif 'city' in name_lower:
            return {
                'type': 'city',
                'name': re.sub(r'\s*city\s*', '', location_name, flags=re.IGNORECASE).strip()
            }
        elif 'town' in name_lower:
            return {
                'type': 'town',
                'name': re.sub(r'\s*town\s*', '', location_name, flags=re.IGNORECASE).strip()
            }
        elif 'village' in name_lower:
            return {
                'type': 'town',
                'name': re.sub(r'\s*village\s*', '', location_name, flags=re.IGNORECASE).strip()
            }
        elif 'metropolitan' in name_lower or 'metro' in name_lower:
            return {
                'type': 'metro',
                'name': location_name
            }
        
        return None
    
    def get_state_fips_code(self, state_abbreviation):
        """Get FIPS code for a state"""
        fips_codes = {
            'AL': '01', 'AK': '02', 'AZ': '04', 'AR': '05', 'CA': '06',
            'CO': '08', 'CT': '09', 'DE': '10', 'FL': '12', 'GA': '13',
            'HI': '15', 'ID': '16', 'IL': '17', 'IN': '18', 'IA': '19',
            'KS': '20', 'KY': '21', 'LA': '22', 'ME': '23', 'MD': '24',
            'MA': '25', 'MI': '26', 'MN': '27', 'MS': '28', 'MO': '29',
            'MT': '30', 'NE': '31', 'NV': '32', 'NH': '33', 'NJ': '34',
            'NM': '35', 'NY': '36', 'NC': '37', 'ND': '38', 'OH': '39',
            'OK': '40', 'OR': '41', 'PA': '42', 'RI': '44', 'SC': '45',
            'SD': '46', 'TN': '47', 'TX': '48', 'UT': '49', 'VT': '50',
            'VA': '51', 'WA': '53', 'WV': '54', 'WI': '55', 'WY': '56'
        }
        return fips_codes.get(state_abbreviation.upper())
    
    def generate_comprehensive_config(self, state_name, state_abbreviation, center_coordinates, postal_codes, regions):
        """
        Generate comprehensive state configuration using multiple data sources
        
        Args:
            state_name (str): Full state name
            state_abbreviation (str): State abbreviation
            center_coordinates (dict): State center coordinates
            postal_codes (list): State postal codes
            regions (dict): State regions configuration
            
        Returns:
            dict: Comprehensive state configuration
        """
        print(f"🏗️ Generating comprehensive configuration for {state_name}...")
        
        # Get FIPS code for Census data
        state_fips = self.get_state_fips_code(state_abbreviation)
        
        # Collect data from multiple sources
        print("📊 Step 1: Collecting Census data...")
        census_data = self.get_census_locations(state_fips) if state_fips else {'counties': set(), 'cities': set(), 'places': set()}
        
        print("🔍 Step 2: Collecting Google Places data...")
        google_data = self.get_google_locations(state_name, state_abbreviation)
        
        print("🔄 Step 3: Combining and deduplicating data...")
        # Combine and deduplicate all location data
        combined_locations = {
            'counties': list(set(census_data['counties']) | set(google_data['counties'])),
            'cities': list(set(census_data['cities']) | set(google_data['cities']) | set(census_data['places'])),
            'towns': list(set(google_data['towns'])),
            'suburbs': list(set(google_data['suburbs'])),
            'metro_areas': list(set(google_data['metro_areas']))
        }
        
        # Create comprehensive state configuration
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
            "suburbs": sorted(combined_locations['suburbs']),
            "metro_areas": sorted(combined_locations['metro_areas']),
            "data_sources": {
                "census_counties": len(census_data['counties']),
                "census_places": len(census_data['places']),
                "google_counties": len(google_data['counties']),
                "google_cities": len(google_data['cities']),
                "google_towns": len(google_data['towns']),
                "google_suburbs": len(google_data['suburbs'])
            }
        }
        
        total_locations = (
            len(state_config['counties']) + 
            len(state_config['cities']) + 
            len(state_config['towns']) + 
            len(state_config['suburbs']) + 
            len(state_config['metro_areas'])
        )
        
        print(f"✅ Generated comprehensive configuration with {total_locations} total locations:")
        print(f"   Counties: {len(state_config['counties'])}")
        print(f"   Cities: {len(state_config['cities'])}")
        print(f"   Towns: {len(state_config['towns'])}")
        print(f"   Suburbs: {len(state_config['suburbs'])}")
        print(f"   Metro Areas: {len(state_config['metro_areas'])}")
        
        return state_config

def main():
    """Main function to discover locations for Pennsylvania only"""
    
    print("🚀 PENNSYLVANIA COMPREHENSIVE LOCATION DISCOVERY")
    print("=" * 60)
    
    discoverer = ComprehensiveStateDiscoverer()
    
    # Pennsylvania configuration
    pennsylvania_config = {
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
    }
    
    print(f"🎯 Focusing on {pennsylvania_config['name']}...")
    
    config = discoverer.generate_comprehensive_config(
        pennsylvania_config['name'],
        pennsylvania_config['abbreviation'], 
        pennsylvania_config['center_coordinates'],
        pennsylvania_config['postal_codes'],
        pennsylvania_config['regions']
    )
    
    # Save Pennsylvania configuration
    output_file = "data/pennsylvania_comprehensive_locations.json"
    os.makedirs('data', exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"💾 Saved Pennsylvania comprehensive configuration to {output_file}")
    print(f"📊 This enhanced data will provide much better church discovery coverage!")
    print(f"🎉 Pennsylvania location discovery complete!")

if __name__ == "__main__":
    main() 