#!/usr/bin/env python3
"""
Stage 1: Church Discovery Module
Optimized discovery with eliminated redundancy and parallel processing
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

# Import Claude classifier
from .claude_classifier import ClaudeCatholicClassifier

# Load environment variables
load_dotenv()

class ChurchDiscovery:
    def __init__(self, use_claude=False):  # Temporarily disable Claude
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
        
    def get_optimized_virginia_locations(self):
        """
        Get optimized list of Virginia locations to search
        Eliminates redundancy between counties and cities
        """
        
        # Independent cities (search these separately)
        independent_cities = [
            "Alexandria", "Bristol", "Buena Vista", "Charlottesville", "Chesapeake",
            "Colonial Heights", "Covington", "Danville", "Emporia", "Fairfax",
            "Falls Church", "Franklin", "Fredericksburg", "Galax", "Hampton",
            "Harrisonburg", "Hopewell", "Lexington", "Lynchburg", "Manassas",
            "Manassas Park", "Martinsville", "Newport News", "Norfolk", "Norton",
            "Petersburg", "Poquoson", "Portsmouth", "Radford", "Richmond",
            "Roanoke", "Salem", "Staunton", "Suffolk", "Virginia Beach",
            "Waynesboro", "Williamsburg", "Winchester"
        ]
        
        # Counties (excluding those that contain independent cities with same name)
        counties = [
            "Accomack", "Albemarle", "Alleghany", "Amelia", "Amherst", "Appomattox",
            "Augusta", "Bath", "Bedford", "Bland", "Botetourt", 
            "Brunswick", "Buchanan", "Buckingham", "Campbell", "Caroline", "Carroll",
            "Charles City", "Charlotte", "Clarke", "Craig", "Culpeper",
            "Cumberland", "Dickenson", "Dinwiddie", "Essex", "Fauquier",
            "Floyd", "Fluvanna", "Franklin", "Frederick", "Giles", "Gloucester",
            "Goochland", "Grayson", "Greene", "Greensville", "Halifax", "Hanover",
            "Henry", "Highland", "Isle of Wight", "James City", "King and Queen",
            "King George", "King William", "Lancaster", "Lee", "Loudoun", "Louisa",
            "Lunenburg", "Madison", "Mathews", "Mecklenburg", "Middlesex", "Montgomery",
            "Nelson", "New Kent", "Northampton", "Northumberland", "Nottoway", "Orange",
            "Page", "Patrick", "Pittsylvania", "Powhatan", "Prince Edward", "Prince George",
            "Prince William", "Pulaski", "Rappahannock", "Roanoke", "Rockbridge",
            "Rockingham", "Russell", "Scott", "Shenandoah", "Smyth", "Southampton",
            "Spotsylvania", "Stafford", "Surry", "Sussex", "Tazewell", "Warren",
            "Washington", "Westmoreland", "Wise", "Wythe", "York"
        ]
        
        return counties, independent_cities
    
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
                query3 = f"catholic church in {location_name.lower()} virginia"
                churches.extend(self._execute_search(query3, location_name, location_type))
                
        except Exception as e:
            print(f"❌ Error searching {location_name} {location_type}: {e}")
        
        return churches
    
    def _execute_search(self, query, location_name, location_type):
        """Execute a single search query with improved strategy"""
        churches = []
        
        try:
            # Strategy 1: Always use location bias to constrain to Virginia
            print(f"   🔍 Searching: '{query}' with Virginia location bias")
            geocode_query = f"{location_name} {location_type}, VA, USA"
            geocode_result = self.gmaps.geocode(geocode_query)
            
            if geocode_result:
                location = geocode_result[0]['geometry']['location']
                places_result = self.gmaps.places(query, location=location, radius=50000)  # 50km radius
            else:
                # Fallback: try to get Virginia center point
                print(f"   ⚠️ Could not geocode {location_name}, using Virginia center")
                virginia_center = {"lat": 37.7693, "lng": -78.1700}  # Virginia center coordinates
                places_result = self.gmaps.places(query, location=virginia_center, radius=50000)
            
            if not places_result.get('results'):
                return churches
            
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
                    
                    # Filter to ensure it's in Virginia
                    if not self._is_in_virginia(address):
                        print(f"        ⏭️ Skipping (not in Virginia): {church_name} - {address}")
                        continue
                    
                    # Check if it's a Catholic church using Claude or fallback
                    if self.is_catholic_church(church_name, address, website):
                        church_data = {
                            "name": church_name,
                            "address": address,
                            "latitude": place_details['result']['geometry']['location']['lat'],
                            "longitude": place_details['result']['geometry']['location']['lng'],
                            "website": website,
                            "phone": place_details['result'].get('formatted_phone_number', ''),
                            "rating": place_details['result'].get('rating', ''),
                            "location": location_name,
                            "location_type": location_type,
                            "state": "VA",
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
        
        # Check for non-Catholic indicators first (immediate rejection)
        for indicator in non_catholic_indicators:
            if indicator in name_lower:
                return False
        
        # Check Catholic church patterns first
        for pattern in catholic_church_patterns:
            if pattern in name_lower:
                return True
        
        # Check for STRONG Catholic indicators (automatic acceptance)
        for indicator in strong_catholic_indicators:
            if indicator in name_lower:
                return True
        
        # WEAK Catholic indicators (need additional validation)
        weak_catholic_indicators = ["st.", "st ", "saint", "holy", "chapel", "church"]
        has_weak_indicator = any(indicator in name_lower for indicator in weak_catholic_indicators)
        
        if has_weak_indicator:
            # Look for additional Catholic context
            catholic_context_indicators = [
                "catholic", "cathedral", "basilica", "shrine", "our lady",
                "sacred heart", "immaculate", "assumption", "annunciation",
                "visitation", "nativity", "ascension", "resurrection",
                "holy trinity", "holy family", "holy cross", "holy name",
                "holy rosary", "holy spirit", "holy angels", "holy redeemer"
            ]
            
            # If it has Catholic context, accept it
            if any(context in name_lower for context in catholic_context_indicators):
                return True
            
            # SPECIAL CASE: If it's "St. [Name] Church" or "St [Name] Church" and we're searching for Catholic churches,
            # it's very likely Catholic (especially common saints like Thomas Aquinas)
            if (("st." in name_lower or "st " in name_lower or "saint" in name_lower) and "church" in name_lower):
                # Common Catholic saints that are very unlikely to be Protestant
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
            
            # If it's "Church of the [Catholic term]", it's likely Catholic
            if "church of the" in name_lower:
                catholic_terms = ["incarnation", "assumption", "nativity", "resurrection"]
                for term in catholic_terms:
                    if term in name_lower:
                        return True
        
        return False
    
    def _is_in_virginia(self, address):
        """Check if an address is in Virginia"""
        if not address:
            return False
        
        address_lower = address.lower()
        
        # Check for Virginia indicators
        virginia_indicators = [
            ", va", ", virginia", " va ", " virginia ",
            "va,", "virginia,", "va.", "virginia."
        ]
        
        for indicator in virginia_indicators:
            if indicator in address_lower:
                return True
        
        # Check for Virginia postal codes (starting with 22, 23, 24)
        import re
        zip_pattern = r'\b(22|23|24)\d{3}\b'
        if re.search(zip_pattern, address):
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
    
    def discover_virginia_churches(self, max_workers=3):
        """Discover all Catholic churches in Virginia with optimized parallel processing"""
        
        print(f"🚀 STAGE 1: VIRGINIA CHURCH DISCOVERY")
        print(f"📍 Eliminated county/city redundancy")
        print(f"⚡ Parallel processing with {max_workers} workers")
        print("=" * 60)
        
        # Get optimized locations
        counties, cities = self.get_optimized_virginia_locations()
        print(f"📊 Processing {len(counties)} counties and {len(cities)} independent cities")
        print(f"📊 Total locations: {len(counties) + len(cities)} (vs 133 in original)")
        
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
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"output/virginia_churches_discovered_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump({
                'churches': self.all_churches,
                'location_results': results,
                'summary': {
                    'total_locations': len(all_locations),
                    'counties_processed': len(counties),
                    'cities_processed': len(cities),
                    'total_churches_found': len(self.all_churches),
                    'total_searches': sum(r.get('churches_found', 0) for r in results),
                    'unique_churches': len(self.all_churches)
                }
            }, f, indent=2)
        
        # Print summary
        print(f"\n📊 STAGE 1 DISCOVERY COMPLETE")
        print("=" * 60)
        print(f"Locations Processed: {len(all_locations)}")
        print(f"Counties: {len(counties)}")
        print(f"Independent Cities: {len(cities)}")
        print(f"Total Churches Found: {len(self.all_churches)}")
        print(f"Results saved to: {filename}")
        
        return {
            'churches': self.all_churches,
            'location_results': results,
            'filename': filename
        }

def main():
    """Main function to discover Virginia churches"""
    
    discoverer = ChurchDiscovery()
    results = discoverer.discover_virginia_churches(max_workers=3)
    
    return results

if __name__ == "__main__":
    main() 