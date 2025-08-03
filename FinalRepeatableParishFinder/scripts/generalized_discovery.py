#!/usr/bin/env python3
"""
Generalized Church Discovery System
Works with any state using state-specific configurations
"""

import requests
import time
import json
import os
from urllib.parse import quote_plus
from tqdm import tqdm
import googlemaps
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from datetime import datetime

# Import our modules
from claude_classifier import ClaudeCatholicClassifier
from state_config import StateConfig

# Load environment variables
load_dotenv()

class GeneralizedChurchDiscovery:
    def __init__(self, state_code: str, use_claude=False):
        """
        Initialize generalized church discovery for any state
        
        Args:
            state_code (str): State code (e.g., 'virginia', 'pennsylvania')
            use_claude (bool): Whether to use Claude for classification
        """
        # Initialize state configuration
        self.state_config = StateConfig(state_code)
        self.state_code = state_code
        
        # Initialize Google Maps API client
        api_key = os.getenv('GOOGLE_MAPS_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY environment variable is required")
        self.gmaps = googlemaps.Client(key=api_key)
        
        # Initialize Claude classifier if requested
        self.use_claude = use_claude
        if use_claude:
            try:
                self.claude_classifier = ClaudeCatholicClassifier()
                print("🤖 Claude classifier initialized")
            except Exception as e:
                print(f"⚠️ Claude classifier failed to initialize: {e}")
                print("🔄 Falling back to rule-based classification")
                self.use_claude = False
        
        # Create data directory
        os.makedirs('data', exist_ok=True)
        os.makedirs('output', exist_ok=True)
        
        # Thread-safe storage
        self.lock = threading.Lock()
        self.all_churches = []
        self.seen_place_ids = set()
        
    def get_optimized_locations(self):
        """
        Get optimized list of locations to search for the current state
        Eliminates redundancy between counties and cities
        """
        return self.state_config.get_locations()
    
    def search_location_catholic_churches(self, location_name, location_type="County"):
        """Search for Catholic churches in a location with improved query strategy"""
        
        print(f"🔍 Searching {location_name} {location_type}")
        churches = []
        
        try:
            # Strategy 1: Simple query format (like web search) - THIS WORKS!
            query1 = f"catholic church in {location_name.lower()}"
            churches.extend(self._execute_search(query1, location_name, location_type))
            
            # Strategy 2: Alternative simple format
            if len(churches) < 3:
                query2 = f"catholic church {location_name.lower()}"
                churches.extend(self._execute_search(query2, location_name, location_type))
            
            # Strategy 3: Fallback to more specific format if needed
            if len(churches) < 5:
                fallback_query = self.state_config.get_fallback_query(location_name)
                churches.extend(self._execute_search(fallback_query, location_name, location_type))
                
        except Exception as e:
            print(f"❌ Error searching {location_name} {location_type}: {e}")
        
        return churches
    
    def _execute_search(self, query, location_name, location_type):
        """Execute a single search query with improved strategy"""
        churches = []
        
        try:
            # Strategy 1: Always use location bias to constrain to the state
            print(f"   🔍 Searching: '{query}' with {self.state_config.name} location bias")
            geocode_query = self.state_config.get_geocode_query(location_name, location_type)
            geocode_result = self.gmaps.geocode(geocode_query)
            
            if geocode_result:
                location = geocode_result[0]['geometry']['location']
                places_result = self.gmaps.places(query, location=location, radius=50000)  # 50km radius
            else:
                # Fallback: try to get state center point
                print(f"   ⚠️ Could not geocode {location_name}, using {self.state_config.name} center")
                center_coords = self.state_config.center_coordinates
                places_result = self.gmaps.places(query, location=center_coords, radius=50000)
            
            if not places_result.get('results'):
                return churches
            
            print(f"📋 Found {len(places_result['results'])} places for '{query}'")
            
            # Process results - check ALL results
            for place in places_result['results']:
                # Get detailed information
                place_details = self.gmaps.place(
                    place['place_id'],
                    fields=['name', 'formatted_address', 'geometry', 'website', 'formatted_phone_number', 'rating']
                )
                
                if place_details.get('result'):
                    church_name = place_details['result'].get('name', '')
                    address = place_details['result'].get('formatted_address', '')
                    website = place_details['result'].get('website', '')
                    
                    # Filter to ensure it's in the target state
                    if not self.state_config.is_in_state(address):
                        print(f"        ⏭️ Skipping (not in {self.state_config.name}): {church_name} - {address}")
                        continue
                    
                    # Check if it's a Catholic church using Claude or fallback
                    if self.is_catholic_church(church_name, address, website):
                        # Determine region for this church
                        lat = place_details['result']['geometry']['location']['lat']
                        lng = place_details['result']['geometry']['location']['lng']
                        region = self.state_config.get_region_for_coordinates(lat, lng)
                        
                        church_data = {
                            "name": church_name,
                            "address": address,
                            "latitude": lat,
                            "longitude": lng,
                            "website": website,
                            "phone": place_details['result'].get('formatted_phone_number', ''),
                            "rating": place_details['result'].get('rating', ''),
                            "location": location_name,
                            "location_type": location_type,
                            "state": self.state_config.abbreviation,
                            "region": region,
                            "query": query,
                            "place_id": place['place_id'],
                            "source": "google_maps_api"
                        }
                        churches.append(church_data)
                        print(f"        ✅ {church_name} - {address}")
                        
                        # Special check for St. Thomas Aquinas
                        if 'thomas aquinas' in church_name.lower():
                            print(f"        🎯 FOUND ST. THOMAS AQUINAS!")
                
                # Rate limiting
                time.sleep(0.3)
                
        except Exception as e:
            print(f"❌ Error in search '{query}': {e}")
        
        return churches
    
    def is_catholic_church(self, name, address=None, website=None):
        """Check if a church name indicates it's Catholic - using Claude or fallback"""
        
        if self.use_claude and hasattr(self, 'claude_classifier'):
            try:
                return self.claude_classifier.is_catholic_church(name, address, website)
            except Exception as e:
                print(f"⚠️ Claude classification failed: {e}")
                print("🔄 Falling back to rule-based classification")
        
        # Fallback to rule-based method
        return self._rule_based_catholic_check(name)
    
    def _rule_based_catholic_check(self, name):
        """Rule-based Catholic church detection (fallback method)"""
        
        name_lower = name.lower()
        
        # STRONG Catholic indicators (must have one of these)
        strong_catholic_indicators = [
            "catholic", "cathedral", "basilica", "shrine", "our lady", 
            "sacred heart", "immaculate", "assumption", "annunciation", 
            "visitation", "nativity", "ascension", "resurrection",
            "holy trinity", "holy family", "holy cross", "holy name",
            "holy rosary", "holy spirit", "holy angels", "holy redeemer",
            "st. francis", "st. mary", "st. joseph", "st. peter", "st. paul",
            "st. john", "st. michael", "st. patrick", "st. thomas",
            "st. andrew", "st. james", "st. luke", "st. mark", "st. matthew",
            "st. stephen", "st. anthony", "st. vincent", "st. dominic",
            "st. augustine", "st. monica", "st. elizabeth", "st. anne",
            "st. cecilia", "st. agnes", "st. rose", "st. clare", "st. teresa",
            "st. bernadette", "st. margaret", "st. catherine", "st. dorothy",
            "st. helen", "st. joan", "st. julia", "st. lucy", "st. martha",
            "st. philomena", "st. rita", "st. theresa", "st. virginia"
        ]
        
        # Catholic church naming patterns
        catholic_church_patterns = [
            "church of the incarnation", "church of the epiphany", 
            "church of the assumption", "church of the nativity",
            "church of the resurrection", "church of the holy spirit",
            "church of the sacred heart", "church of the immaculate conception",
            "church of the blessed sacrament", "church of the good shepherd",
            "church of the holy family", "church of the holy cross",
            "church of the holy name", "church of the holy rosary"
        ]
        
        # NON-Catholic indicators (immediate rejection)
        non_catholic_indicators = [
            "baptist", "methodist", "lutheran", "presbyterian", "episcopal",
            "anglican", "orthodox", "mormon", "jehovah", "seventh day",
            "christian science", "unitarian", "quaker", "mennonite",
            "assembly of god", "pentecostal", "nazarene", "church of christ",
            "church of god", "salvation army", "evangelical", "fundamentalist",
            "reformed", "calvinist", "congregational", "disciples of christ",
            "free will baptist", "southern baptist", "american baptist",
            "united methodist", "african methodist", "christian methodist",
            "united church of christ", "church of the brethren", "brethren",
            "amish", "hutterite", "moravian", "wesleyan", "nazarene",
            "free methodist", "evangelical free", "grace", "gospel",
            "community church", "non-denominational", "interdenominational"
        ]
        
        # Check non-Catholic first
        for indicator in non_catholic_indicators:
            if indicator in name_lower:
                return False
        
        # Check Catholic church patterns
        for pattern in catholic_church_patterns:
            if pattern in name_lower:
                return True
        
        # Check Catholic indicators
        for indicator in strong_catholic_indicators:
            if indicator in name_lower:
                return True
        
        # Check for common Catholic saints
        if ("st." in name_lower or "saint" in name_lower) and "church" in name_lower:
            common_catholic_saints = [
                "thomas aquinas", "francis", "mary", "joseph", "peter", "paul",
                "john", "michael", "patrick", "andrew", "james", "luke", "mark",
                "matthew", "stephen", "anthony", "vincent", "dominic", "augustine",
                "monica", "elizabeth", "anne", "cecilia", "agnes", "rose", "clare",
                "teresa", "bernadette", "margaret", "catherine", "dorothy", "helen",
                "joan", "julia", "lucy", "martha", "philomena", "rita", "theresa"
            ]
            
            for saint in common_catholic_saints:
                if saint in name_lower:
                    return True
        
        return False
    
    def add_church_thread_safe(self, church):
        """Add church to results in a thread-safe manner"""
        with self.lock:
            if church['place_id'] not in self.seen_place_ids:
                self.seen_place_ids.add(church['place_id'])
                self.all_churches.append(church)
                return True
            return False
    
    def search_location_worker(self, location_name, location_type):
        """Worker function for parallel processing"""
        churches = self.search_location_catholic_churches(location_name, location_type)
        
        # Add churches thread-safely
        added_count = 0
        for church in churches:
            if self.add_church_thread_safe(church):
                added_count += 1
        
        return {
            'location': location_name,
            'type': location_type,
            'churches_found': len(churches),
            'unique_added': added_count
        }
    
    def discover_churches(self, max_workers=3):
        """Discover all Catholic churches in the state with optimized parallel processing"""
        
        print(f"🚀 STAGE 1: {self.state_config.name.upper()} CHURCH DISCOVERY")
        print(f"📍 Eliminated county/city redundancy")
        print(f"⚡ Parallel processing with {max_workers} workers")
        print("=" * 60)
        
        # Get optimized locations
        counties, cities = self.get_optimized_locations()
        print(f"📊 Processing {len(counties)} counties and {len(cities)} independent cities")
        print(f"📊 Total locations: {len(counties) + len(cities)}")
        
        # Combine all locations
        all_locations = []
        for county in counties:
            all_locations.append((county, "County"))
        for city in cities:
            all_locations.append((city, "City"))
        
        results = []
        
        # Process with thread pool
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_location = {
                executor.submit(self.search_location_worker, name, loc_type): (name, loc_type)
                for name, loc_type in all_locations
            }
            
            # Process completed tasks with progress bar
            with tqdm(total=len(all_locations), desc="🔍 Searching", unit="location") as pbar:
                for future in as_completed(future_to_location):
                    location_name, location_type = future_to_location[future]
                    
                    try:
                        result = future.result()
                        results.append(result)
                        pbar.set_description(f"✅ {location_name}")
                        pbar.update(1)
                        
                    except Exception as e:
                        print(f"❌ Error processing {location_name} {location_type}: {e}")
                        results.append({
                            'location': location_name,
                            'type': location_type,
                            'churches_found': 0,
                            'unique_added': 0,
                            'error': str(e)
                        })
                        pbar.update(1)
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/{self.state_code}_churches_discovered_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump({
                "state": self.state_config.name,
                "state_code": self.state_code,
                "discovery_date": timestamp,
                "total_churches": len(self.all_churches),
                "results_summary": results,
                "churches": self.all_churches
            }, f, indent=2)
        
        print(f"\n📊 STAGE 1 DISCOVERY COMPLETE")
        print("=" * 60)
        print(f"Locations Processed: {len(all_locations)}")
        print(f"Counties: {len(counties)}")
        print(f"Independent Cities: {len(cities)}")
        print(f"Total Churches Found: {len(self.all_churches)}")
        print(f"Results saved to: {filename}")
        
        return self.all_churches

def main():
    """Main function - can be called with state parameter"""
    import sys
    
    # Default to Virginia if no state specified
    state_code = sys.argv[1] if len(sys.argv) > 1 else 'virginia'
    
    try:
        # Initialize discovery for the specified state
        discovery = GeneralizedChurchDiscovery(state_code, use_claude=False)
        
        # Run discovery
        churches = discovery.discover_churches(max_workers=3)
        
        print(f"\n✅ Discovery complete for {discovery.state_config.name}!")
        print(f"📊 Found {len(churches)} Catholic churches")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Available states:", ", ".join(get_available_states()))

if __name__ == "__main__":
    main() 