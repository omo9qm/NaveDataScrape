#!/usr/bin/env python3
"""
Enhanced Church Discovery Engine
Uses comprehensive location data from multiple sources for better church discovery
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

# Import our modules
from claude_classifier import ClaudeCatholicClassifier
from state_config import StateConfig

# Load environment variables
load_dotenv()

class EnhancedChurchDiscovery:
    def __init__(self, state_code: str, use_claude=False):
        """
        Initialize enhanced church discovery for any state
        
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
        
    def get_comprehensive_locations(self):
        """
        Get comprehensive list of locations to search for the current state
        Includes counties, cities, towns, suburbs, and metro areas
        """
        config = self.state_config.config
        
        locations = []
        
        # Add counties
        for county in config.get('counties', []):
            locations.append({
                'name': county,
                'type': 'County',
                'priority': 'high'
            })
        
        # Add independent cities
        for city in config.get('independent_cities', []):
            locations.append({
                'name': city,
                'type': 'City',
                'priority': 'high'
            })
        
        # Add towns
        for town in config.get('towns', []):
            locations.append({
                'name': town,
                'type': 'Town',
                'priority': 'medium'
            })
        
        # Add suburbs
        for suburb in config.get('suburbs', []):
            locations.append({
                'name': suburb,
                'type': 'Suburb',
                'priority': 'medium'
            })
        
        # Add metro areas
        for metro in config.get('metro_areas', []):
            locations.append({
                'name': metro,
                'type': 'Metro Area',
                'priority': 'high'
            })
        
        # Remove duplicates and sort by priority
        unique_locations = {}
        for location in locations:
            key = f"{location['name']}_{location['type']}"
            if key not in unique_locations:
                unique_locations[key] = location
        
        # Sort by priority (high first, then medium)
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        sorted_locations = sorted(
            unique_locations.values(),
            key=lambda x: priority_order.get(x['priority'], 3)
        )
        
        print(f"📍 Found {len(sorted_locations)} unique locations to search:")
        print(f"   High priority: {len([l for l in sorted_locations if l['priority'] == 'high'])}")
        print(f"   Medium priority: {len([l for l in sorted_locations if l['priority'] == 'medium'])}")
        
        return sorted_locations
    
    def search_location_catholic_churches(self, location_info):
        """Search for Catholic churches in a location with enhanced query strategy"""
        
        location_name = location_info['name']
        location_type = location_info['type']
        priority = location_info['priority']
        
        print(f"🔍 Searching {location_name} {location_type} (Priority: {priority})")
        churches = []
        
        try:
            # Enhanced query strategies based on location type and priority
            queries = self._generate_search_queries(location_name, location_type, priority)
            
            for query in queries:
                churches.extend(self._execute_search(query, location_name, location_type))
                
                # Rate limiting
                time.sleep(0.5)
                
        except Exception as e:
            print(f"❌ Error searching {location_name} {location_type}: {e}")
        
        return churches
    
    def _generate_search_queries(self, location_name, location_type, priority):
        """Generate search queries based on location type and priority"""
        queries = []
        
        # Base queries for all location types
        base_queries = [
            f"catholic church in {location_name.lower()}",
            f"catholic church {location_name.lower()}"
        ]
        
        # Add location-specific queries
        if location_type == 'County':
            queries.extend([
                f"catholic church in {location_name.lower()} county",
                f"catholic parishes in {location_name.lower()} county"
            ])
        elif location_type == 'City':
            queries.extend([
                f"catholic church in {location_name.lower()} city",
                f"catholic parishes in {location_name.lower()}",
                f"roman catholic church {location_name.lower()}"
            ])
        elif location_type == 'Suburb':
            queries.extend([
                f"catholic church in {location_name.lower()} suburb",
                f"catholic parish {location_name.lower()}"
            ])
        elif location_type == 'Metro Area':
            queries.extend([
                f"catholic church in {location_name.lower()} metropolitan area",
                f"catholic parishes in {location_name.lower()} metro"
            ])
        
        # Add state-specific queries for high priority locations
        if priority == 'high':
            queries.extend([
                f"catholic church in {location_name.lower()} {self.state_config.abbreviation.lower()}",
                f"roman catholic parish {location_name.lower()} {self.state_config.abbreviation.lower()}"
            ])
        
        # Combine base and specific queries
        all_queries = base_queries + queries
        
        # Remove duplicates while preserving order
        seen = set()
        unique_queries = []
        for query in all_queries:
            if query not in seen:
                seen.add(query)
                unique_queries.append(query)
        
        return unique_queries
    
    def _execute_search(self, query, location_name, location_type):
        """Execute a single search query with enhanced strategy"""
        churches = []
        
        try:
            # Use Google Places API with enhanced parameters
            places_result = self.gmaps.places(
                query,
                location=self.state_config.center_coordinates,
                radius=50000,  # 50km radius
                type='church'
            )
            
            print(f"   🔍 Searching: '{query}' with {self.state_config.name} location bias")
            
            for place in places_result.get('results', []):
                church = self._process_place_result(place, location_name, location_type, query)
                if church:
                    churches.append(church)
            
            # Handle pagination for more results
            while 'next_page_token' in places_result:
                time.sleep(2)  # Wait for token to become valid
                try:
                    places_result = self.gmaps.places(
                        query,
                        page_token=places_result['next_page_token']
                    )
                    
                    for place in places_result.get('results', []):
                        church = self._process_place_result(place, location_name, location_type, query)
                        if church:
                            churches.append(church)
                            
                except Exception as e:
                    print(f"    ⚠️ Pagination error: {e}")
                    break
            
            print(f"📋 Found {len(churches)} places for '{query}'")
            
        except Exception as e:
            print(f"    ❌ Search error: {e}")
        
        return churches
    
    def _process_place_result(self, place, location_name, location_type, query):
        """Process a single place result from Google Places API"""
        place_id = place.get('place_id')
        
        # Skip if we've already seen this place
        if place_id in self.seen_place_ids:
            return None
        
        # Extract basic information
        name = place.get('name', '')
        address = place.get('formatted_address', '')
        location = place.get('geometry', {}).get('location', {})
        rating = place.get('rating', 'N/A')
        
        # Get additional details
        try:
            place_details = self.gmaps.place(place_id, fields=['website', 'formatted_phone_number'])
            website = place_details.get('result', {}).get('website', '')
            phone = place_details.get('result', {}).get('formatted_phone_number', '')
        except:
            website = ''
            phone = ''
        
        # Check if it's in the target state using multiple validation methods
        if not self._is_in_state(address, location):
            print(f"        ⏭️ Skipping (not in {self.state_config.name}): {name} - {address}")
            return None
        
        # Classify as Catholic
        is_catholic = self.is_catholic_church(name, address, website)
        
        if is_catholic:
            # Determine region based on coordinates
            region = self.state_config.get_region_for_coordinates(
                location.get('lat', 0),
                location.get('lng', 0)
            )
            
            church = {
                'name': name,
                'address': address,
                'latitude': location.get('lat'),
                'longitude': location.get('lng'),
                'website': website,
                'phone': phone,
                'rating': rating,
                'location': location_name,
                'location_type': location_type,
                'state': self.state_config.abbreviation,
                'region': region,
                'query': query,
                'place_id': place_id,
                'source': 'google_maps_api'
            }
            
            # Add to seen places
            self.seen_place_ids.add(place_id)
            
            print(f"        ✅ {name} - {address}")
            return church
        else:
            print(f"        ❌ Not Catholic: {name} - {address}")
            return None
    
    def is_catholic_church(self, name, address=None, website=None):
        """Determine if a church is Catholic using enhanced classification"""
        if self.use_claude:
            try:
                return self.claude_classifier.is_catholic_church(name, address, website)
            except Exception as e:
                print(f"    ⚠️ Claude classification failed: {e}")
                return self._rule_based_catholic_check(name)
        else:
            return self._rule_based_catholic_check(name)
    
    def _rule_based_catholic_check(self, name):
        """Enhanced rule-based Catholic church classification"""
        name_lower = name.lower()
        
        # Strong Catholic indicators
        strong_catholic = [
            "catholic", "cathedral", "basilica", "shrine", "our lady",
            "sacred heart", "immaculate", "assumption", "annunciation",
            "visitation", "nativity", "ascension", "resurrection",
            "holy trinity", "holy family", "holy cross", "holy name",
            "holy rosary", "holy spirit", "holy angels", "holy redeemer",
            "st.", "saint", "st ", "saint "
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
        
        # Non-Catholic indicators
        non_catholic = [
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
        for indicator in non_catholic:
            if indicator in name_lower:
                return False
        
        # Check Catholic church patterns
        for pattern in catholic_church_patterns:
            if pattern in name_lower:
                return True
        
        # Check Catholic indicators
        for indicator in strong_catholic:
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
    
    def _is_in_state(self, address, location_coords=None):
        """Check if an address is in the target state using multiple validation methods"""
        # First try the state config validation
        if self.state_config.is_in_state(address):
            return True
        
        # If we have coordinates, validate using geographic bounds
        if location_coords and 'lat' in location_coords and 'lng' in location_coords:
            lat = location_coords['lat']
            lng = location_coords['lng']
            
            # Get state center and check if within reasonable distance
            state_center = self.state_config.center_coordinates
            if state_center and 'lat' in state_center and 'lng' in state_center:
                # Calculate distance (rough approximation)
                import math
                lat_diff = abs(lat - state_center['lat'])
                lng_diff = abs(lng - state_center['lng'])
                
                # If coordinates are within reasonable bounds of state center, accept it
                # This is a rough check - most states are within 2-3 degrees of their center
                if lat_diff < 3.0 and lng_diff < 3.0:
                    return True
        
        # Additional validation: check for state abbreviation in address
        if address:
            address_lower = address.lower()
            state_abbr = self.state_config.abbreviation.lower()
            state_name = self.state_config.name.lower()
            
            # Check for state abbreviation or name
            if f", {state_abbr}" in address_lower or f" {state_abbr} " in address_lower:
                return True
            if state_name in address_lower:
                return True
        
        return False
    
    def add_church_thread_safe(self, church):
        """Add church to results in a thread-safe manner"""
        with self.lock:
            self.all_churches.append(church)
    
    def search_location_worker(self, location_info):
        """Worker function for parallel location searching"""
        churches = self.search_location_catholic_churches(location_info)
        
        for church in churches:
            self.add_church_thread_safe(church)
        
        return len(churches)
    
    def discover_churches(self, max_workers=3):
        """
        Discover Catholic churches using comprehensive location data
        
        Args:
            max_workers (int): Number of parallel workers
            
        Returns:
            list: List of discovered churches
        """
        print(f"🚀 ENHANCED CHURCH DISCOVERY FOR {self.state_config.name.upper()}")
        print(f"{'='*60}")
        
        # Get comprehensive locations
        locations = self.get_comprehensive_locations()
        
        if not locations:
            print("❌ No locations found to search")
            return []
        
        print(f"🔍 Searching {len(locations)} locations for Catholic churches...")
        print(f"🔄 Using {max_workers} parallel workers")
        print()
        
        # Process locations in parallel
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all location searches
            future_to_location = {
                executor.submit(self.search_location_worker, location): location 
                for location in locations
            }
            
            # Process completed searches
            for future in tqdm(as_completed(future_to_location), total=len(locations), desc="Searching locations"):
                location = future_to_location[future]
                try:
                    churches_found = future.result()
                    print(f"✅ {location['name']}: {churches_found} churches found")
                except Exception as e:
                    print(f"❌ {location['name']}: Error - {e}")
        
        # Generate results summary
        results_summary = self._generate_results_summary(locations)
        
        # Create final results
        results = {
            "state": self.state_config.name,
            "state_code": self.state_code,
            "discovery_date": time.strftime("%Y%m%d_%H%M%S"),
            "total_churches": len(self.all_churches),
            "results_summary": results_summary,
            "churches": self.all_churches
        }
        
        # Save results
        output_file = f"output/{self.state_code}_churches_discovered_{results['discovery_date']}.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n📊 STAGE 1 DISCOVERY COMPLETE")
        print(f"{'='*60}")
        print(f"Locations Processed: {len(locations)}")
        print(f"Total Churches Found: {len(self.all_churches)}")
        print(f"Results saved to: {output_file}")
        
        return self.all_churches
    
    def _generate_results_summary(self, locations):
        """Generate summary of discovery results by location"""
        summary = []
        
        # Group churches by location
        churches_by_location = {}
        for church in self.all_churches:
            location_key = f"{church['location']}_{church['location_type']}"
            if location_key not in churches_by_location:
                churches_by_location[location_key] = []
            churches_by_location[location_key].append(church)
        
        # Create summary entries
        for location in locations:
            location_key = f"{location['name']}_{location['type']}"
            churches_found = churches_by_location.get(location_key, [])
            
            summary.append({
                "location": location['name'],
                "type": location['type'],
                "churches_found": len(churches_found),
                "unique_added": len(churches_found)  # All are unique due to place_id deduplication
            })
        
        return summary

def main():
    """Main function for enhanced church discovery"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python enhanced_discovery.py <state_code> [max_workers]")
        print("Example: python enhanced_discovery.py pennsylvania 3")
        return
    
    state_code = sys.argv[1].lower()
    max_workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    
    try:
        discovery = EnhancedChurchDiscovery(state_code, use_claude=False)
        churches = discovery.discover_churches(max_workers=max_workers)
        
        print(f"\n✅ Enhanced discovery complete for {discovery.state_config.name}!")
        print(f"📊 Found {len(churches)} Catholic churches")
        
    except Exception as e:
        print(f"❌ Error during enhanced discovery: {e}")

if __name__ == "__main__":
    main() 