#!/usr/bin/env python3
"""
Complete National Catholic Church Discovery Pipeline
Runs the entire discovery process for all 50 US states in 5 batches of 10 states each
"""

import os
import sys
import json
import time
import argparse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_discovery import EnhancedChurchDiscovery
from universal_church_mapper import UniversalChurchMapper

# All 50 US states with their coordinates - organized in 5 batches of 10
US_STATES_BATCHES = {
    'batch1': {
        'alabama': {'name': 'Alabama', 'abbreviation': 'AL', 'center': {'lat': 32.3182, 'lng': -86.9023}},
        'alaska': {'name': 'Alaska', 'abbreviation': 'AK', 'center': {'lat': 63.5887, 'lng': -154.4931}},
        'arizona': {'name': 'Arizona', 'abbreviation': 'AZ', 'center': {'lat': 33.7298, 'lng': -111.4312}},
        'arkansas': {'name': 'Arkansas', 'abbreviation': 'AR', 'center': {'lat': 34.9697, 'lng': -92.3731}},
        'california': {'name': 'California', 'abbreviation': 'CA', 'center': {'lat': 36.7783, 'lng': -119.4179}},
        'colorado': {'name': 'Colorado', 'abbreviation': 'CO', 'center': {'lat': 39.5501, 'lng': -105.7821}},
        'connecticut': {'name': 'Connecticut', 'abbreviation': 'CT', 'center': {'lat': 41.6032, 'lng': -73.0877}},
        'delaware': {'name': 'Delaware', 'abbreviation': 'DE', 'center': {'lat': 39.3185, 'lng': -75.5071}},
        'florida': {'name': 'Florida', 'abbreviation': 'FL', 'center': {'lat': 27.6648, 'lng': -81.5158}},
        'georgia': {'name': 'Georgia', 'abbreviation': 'GA', 'center': {'lat': 32.1656, 'lng': -82.9001}}
    },
    'batch2': {
        'hawaii': {'name': 'Hawaii', 'abbreviation': 'HI', 'center': {'lat': 19.8968, 'lng': -155.5828}},
        'idaho': {'name': 'Idaho', 'abbreviation': 'ID', 'center': {'lat': 44.2405, 'lng': -114.4788}},
        'illinois': {'name': 'Illinois', 'abbreviation': 'IL', 'center': {'lat': 40.3495, 'lng': -88.9861}},
        'indiana': {'name': 'Indiana', 'abbreviation': 'IN', 'center': {'lat': 39.8494, 'lng': -86.2583}},
        'iowa': {'name': 'Iowa', 'abbreviation': 'IA', 'center': {'lat': 42.0329, 'lng': -93.4718}},
        'kansas': {'name': 'Kansas', 'abbreviation': 'KS', 'center': {'lat': 38.5266, 'lng': -96.7265}},
        'kentucky': {'name': 'Kentucky', 'abbreviation': 'KY', 'center': {'lat': 37.6681, 'lng': -84.6701}},
        'louisiana': {'name': 'Louisiana', 'abbreviation': 'LA', 'center': {'lat': 31.1695, 'lng': -91.8678}},
        'maine': {'name': 'Maine', 'abbreviation': 'ME', 'center': {'lat': 44.6939, 'lng': -69.3819}},
        'maryland': {'name': 'Maryland', 'abbreviation': 'MD', 'center': {'lat': 39.0639, 'lng': -76.8021}}
    },
    'batch3': {
        'massachusetts': {'name': 'Massachusetts', 'abbreviation': 'MA', 'center': {'lat': 42.2304, 'lng': -71.5301}},
        'michigan': {'name': 'Michigan', 'abbreviation': 'MI', 'center': {'lat': 44.3148, 'lng': -85.6024}},
        'minnesota': {'name': 'Minnesota', 'abbreviation': 'MN', 'center': {'lat': 46.7296, 'lng': -94.6859}},
        'mississippi': {'name': 'Mississippi', 'abbreviation': 'MS', 'center': {'lat': 32.7416, 'lng': -89.6787}},
        'missouri': {'name': 'Missouri', 'abbreviation': 'MO', 'center': {'lat': 38.4561, 'lng': -92.2884}},
        'montana': {'name': 'Montana', 'abbreviation': 'MT', 'center': {'lat': 46.8797, 'lng': -110.3626}},
        'nebraska': {'name': 'Nebraska', 'abbreviation': 'NE', 'center': {'lat': 41.4925, 'lng': -99.9018}},
        'nevada': {'name': 'Nevada', 'abbreviation': 'NV', 'center': {'lat': 38.8026, 'lng': -116.4194}},
        'new_hampshire': {'name': 'New Hampshire', 'abbreviation': 'NH', 'center': {'lat': 43.1939, 'lng': -71.5724}},
        'new_jersey': {'name': 'New Jersey', 'abbreviation': 'NJ', 'center': {'lat': 40.0583, 'lng': -74.4057}}
    },
    'batch4': {
        'new_mexico': {'name': 'New Mexico', 'abbreviation': 'NM', 'center': {'lat': 34.5199, 'lng': -105.8701}},
        'new_york': {'name': 'New York', 'abbreviation': 'NY', 'center': {'lat': 42.1657, 'lng': -74.9481}},
        'north_carolina': {'name': 'North Carolina', 'abbreviation': 'NC', 'center': {'lat': 35.7596, 'lng': -79.0193}},
        'north_dakota': {'name': 'North Dakota', 'abbreviation': 'ND', 'center': {'lat': 47.5515, 'lng': -101.0020}},
        'ohio': {'name': 'Ohio', 'abbreviation': 'OH', 'center': {'lat': 40.4173, 'lng': -82.9071}},
        'oklahoma': {'name': 'Oklahoma', 'abbreviation': 'OK', 'center': {'lat': 35.0078, 'lng': -97.0929}},
        'oregon': {'name': 'Oregon', 'abbreviation': 'OR', 'center': {'lat': 44.5720, 'lng': -122.0709}},
        'pennsylvania': {'name': 'Pennsylvania', 'abbreviation': 'PA', 'center': {'lat': 40.5908, 'lng': -77.2098}},
        'rhode_island': {'name': 'Rhode Island', 'abbreviation': 'RI', 'center': {'lat': 41.6809, 'lng': -71.5118}},
        'south_carolina': {'name': 'South Carolina', 'abbreviation': 'SC', 'center': {'lat': 33.8569, 'lng': -80.9450}}
    },
    'batch5': {
        'south_dakota': {'name': 'South Dakota', 'abbreviation': 'SD', 'center': {'lat': 44.2998, 'lng': -99.4388}},
        'tennessee': {'name': 'Tennessee', 'abbreviation': 'TN', 'center': {'lat': 35.7478, 'lng': -86.6923}},
        'texas': {'name': 'Texas', 'abbreviation': 'TX', 'center': {'lat': 31.9686, 'lng': -99.9018}},
        'utah': {'name': 'Utah', 'abbreviation': 'UT', 'center': {'lat': 39.3210, 'lng': -111.0937}},
        'vermont': {'name': 'Vermont', 'abbreviation': 'VT', 'center': {'lat': 44.0459, 'lng': -72.7107}},
        'virginia': {'name': 'Virginia', 'abbreviation': 'VA', 'center': {'lat': 37.4316, 'lng': -78.6569}},
        'washington': {'name': 'Washington', 'abbreviation': 'WA', 'center': {'lat': 47.7511, 'lng': -120.7401}},
        'west_virginia': {'name': 'West Virginia', 'abbreviation': 'WV', 'center': {'lat': 38.5976, 'lng': -80.4549}},
        'wisconsin': {'name': 'Wisconsin', 'abbreviation': 'WI', 'center': {'lat': 44.2685, 'lng': -89.6165}},
        'wyoming': {'name': 'Wyoming', 'abbreviation': 'WY', 'center': {'lat': 42.7475, 'lng': -107.2085}}
    }
}

class CompleteNationalDiscovery:
    def __init__(self, max_workers=3, use_claude=False, skip_county_discovery=False):
        """
        Initialize complete national discovery
        
        Args:
            max_workers (int): Number of parallel workers
            use_claude (bool): Whether to use Claude for classification
            skip_county_discovery (bool): Skip county discovery if configs exist
        """
        self.max_workers = max_workers
        self.use_claude = use_claude
        self.skip_county_discovery = skip_county_discovery
        self.results = {}
        self.lock = threading.Lock()
        
        # Create directories
        os.makedirs('data', exist_ok=True)
        os.makedirs('output', exist_ok=True)
        os.makedirs('output/maps', exist_ok=True)
        os.makedirs('output/data', exist_ok=True)
        
        # Load environment variables
        from dotenv import load_dotenv
        load_dotenv()
        
        # Check for API key
        api_key = os.getenv('GOOGLE_MAPS_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY environment variable is required")
        
        self.gmaps = None
        if not skip_county_discovery:
            import googlemaps
            self.gmaps = googlemaps.Client(key=api_key)
    
    def discover_counties_for_state(self, state_code, state_info):
        """
        Discover counties and independent cities for a state
        
        Args:
            state_code (str): State code (e.g., 'alabama')
            state_info (dict): State information with name and coordinates
            
        Returns:
            dict: State configuration with counties and cities
        """
        print(f"🔍 Discovering counties for {state_info['name']}")
        
        counties = []
        independent_cities = []
        
        try:
            # Search for counties
            places_result = self.gmaps.places(
                f"counties in {state_info['name']}",
                location=state_info['center'],
                radius=500000,
                type='administrative_area_level_2'
            )
            
            for place in places_result.get('results', []):
                name = place.get('name', '')
                if name and 'county' in name.lower():
                    county_name = name.replace(' County', '').replace(' county', '')
                    counties.append(county_name)
                    print(f"  ✅ Found county: {county_name}")
            
            # Search for independent cities
            places_result = self.gmaps.places(
                f"independent cities in {state_info['name']}",
                location=state_info['center'],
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
            print(f"❌ Error discovering counties for {state_info['name']}: {e}")
        
        # Create state configuration
        config = {
            "name": state_info['name'],
            "abbreviation": state_info['abbreviation'],
            "center_coordinates": state_info['center'],
            "state_indicators": [
                f", {state_code.lower()}", f", {state_info['name'].lower()}", 
                f" {state_code.lower()} ", f" {state_info['name'].lower()} ",
                f"{state_code.lower()},", f"{state_info['name'].lower()},",
                f"{state_code.lower()}.", f"{state_info['name'].lower()}."
            ],
            "counties": counties,
            "independent_cities": independent_cities
        }
        
        print(f"📊 {state_info['name']}: {len(counties)} counties, {len(independent_cities)} independent cities")
        return config
    
    def discover_counties_for_batch(self, batch_name, batch_states):
        """
        Discover counties for a batch of states
        
        Args:
            batch_name (str): Name of the batch (e.g., 'batch1')
            batch_states (dict): Dictionary of states in this batch
        """
        print(f"\n🌍 Starting county discovery for {batch_name} ({len(batch_states)} states)...")
        
        batch_configs = {}
        
        for state_code, state_info in batch_states.items():
            config = self.discover_counties_for_state(state_code, state_info)
            batch_configs[state_code] = config
            
            # Save individual state config
            config_file = f"data/{state_code}_config.json"
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            print(f"💾 Saved config for {state_info['name']}")
        
        # Save batch config
        batch_config_file = f"data/{batch_name}_configs.json"
        with open(batch_config_file, 'w') as f:
            json.dump(batch_configs, f, indent=2)
        
        print(f"✅ County discovery complete for {batch_name}! Saved {len(batch_configs)} state configs")
        return batch_configs
    
    def discover_counties_for_all_batches(self):
        """
        Discover counties for all 5 batches
        """
        print("🌍 Starting county discovery for all 5 batches...")
        
        all_configs = {}
        
        for batch_name, batch_states in US_STATES_BATCHES.items():
            batch_configs = self.discover_counties_for_batch(batch_name, batch_states)
            all_configs.update(batch_configs)
        
        # Save complete config
        complete_config_file = "data/complete_state_configs.json"
        with open(complete_config_file, 'w') as f:
            json.dump(all_configs, f, indent=2)
        
        print(f"✅ County discovery complete for all batches! Saved {len(all_configs)} total state configs")
        return all_configs
    
    def discover_churches_for_state(self, state_code):
        """
        Discover Catholic churches in a single state
        
        Args:
            state_code (str): State code (e.g., 'california')
            
        Returns:
            dict: Results summary
        """
        try:
            print(f"🚀 Starting church discovery for {state_code.title()}")
            
            # Initialize discovery engine
            discovery = EnhancedChurchDiscovery(state_code, use_claude=self.use_claude)
            
            # Discover churches
            churches = discovery.discover_churches(max_workers=self.max_workers)
            
            # Save results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"output/data/{state_code}_churches_discovered_{timestamp}.json"
            
            with open(output_file, 'w') as f:
                json.dump(churches, f, indent=2)
            
            # Create map
            mapper = UniversalChurchMapper()
            map_file = mapper.map_from_file(output_file, f"output/maps/{state_code}_catholic_map_{timestamp}.html")
            
            result = {
                'state': state_code,
                'churches_found': len(churches),
                'data_file': output_file,
                'map_file': map_file,
                'timestamp': timestamp,
                'success': True
            }
            
            print(f"✅ {state_code.title()}: {len(churches)} churches found")
            return result
            
        except Exception as e:
            print(f"❌ {state_code.title()}: Error - {e}")
            return {
                'state': state_code,
                'churches_found': 0,
                'data_file': None,
                'map_file': None,
                'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S"),
                'success': False,
                'error': str(e)
            }
    
    def discover_churches_for_batch(self, batch_name, batch_states):
        """
        Discover churches for a batch of states using parallel processing
        
        Args:
            batch_name (str): Name of the batch (e.g., 'batch1')
            batch_states (dict): Dictionary of states in this batch
        """
        print(f"\n⛪ Starting church discovery for {batch_name} ({len(batch_states)} states)...")
        
        batch_results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all state discovery tasks for this batch
            future_to_state = {
                executor.submit(self.discover_churches_for_state, state_code): state_code 
                for state_code in batch_states.keys()
            }
            
            # Process completed tasks
            for future in as_completed(future_to_state):
                state_code = future_to_state[future]
                try:
                    result = future.result()
                    batch_results[state_code] = result
                    with self.lock:
                        self.results[state_code] = result
                except Exception as e:
                    print(f"❌ Exception for {state_code}: {e}")
                    error_result = {
                        'state': state_code,
                        'churches_found': 0,
                        'success': False,
                        'error': str(e)
                    }
                    batch_results[state_code] = error_result
                    with self.lock:
                        self.results[state_code] = error_result
        
        # Save batch results
        batch_results_file = f"output/{batch_name}_results.json"
        with open(batch_results_file, 'w') as f:
            json.dump(batch_results, f, indent=2)
        
        # Calculate batch summary
        total_churches = sum(r.get('churches_found', 0) for r in batch_results.values())
        successful_states = sum(1 for r in batch_results.values() if r.get('success', False))
        
        print(f"✅ Church discovery complete for {batch_name}!")
        print(f"   States: {len(batch_states)}")
        print(f"   Successful: {successful_states}")
        print(f"   Total Churches: {total_churches:,}")
        
        return batch_results
    
    def discover_churches_for_all_batches(self):
        """
        Discover churches for all 5 batches
        """
        print("⛪ Starting church discovery for all 5 batches...")
        
        for batch_name, batch_states in US_STATES_BATCHES.items():
            self.discover_churches_for_batch(batch_name, batch_states)
        
        print("✅ Church discovery complete for all batches!")
        return self.results
    
    def generate_national_summary(self):
        """
        Generate a comprehensive national summary
        """
        print("📊 Generating national summary...")
        
        total_churches = 0
        successful_states = 0
        failed_states = 0
        
        for state_code, result in self.results.items():
            if result.get('success', False):
                successful_states += 1
                total_churches += result.get('churches_found', 0)
            else:
                failed_states += 1
        
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_states': len([state for batch in US_STATES_BATCHES.values() for state in batch.keys()]),
            'successful_states': successful_states,
            'failed_states': failed_states,
            'total_churches': total_churches,
            'average_churches_per_state': total_churches / successful_states if successful_states > 0 else 0,
            'state_results': self.results,
            'batch_summary': {}
        }
        
        # Add batch summaries
        for batch_name, batch_states in US_STATES_BATCHES.items():
            batch_churches = sum(self.results.get(state, {}).get('churches_found', 0) for state in batch_states.keys())
            batch_successful = sum(1 for state in batch_states.keys() if self.results.get(state, {}).get('success', False))
            summary['batch_summary'][batch_name] = {
                'states': len(batch_states),
                'successful': batch_successful,
                'churches': batch_churches
            }
        
        # Save summary
        summary_file = "output/national_discovery_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"📈 National Summary:")
        print(f"   Total States: {summary['total_states']}")
        print(f"   Successful: {successful_states}")
        print(f"   Failed: {failed_states}")
        print(f"   Total Churches: {total_churches:,}")
        print(f"   Average per State: {total_churches / successful_states if successful_states > 0 else 0:.1f}")
        
        print(f"\n📊 Batch Summary:")
        for batch_name, batch_info in summary['batch_summary'].items():
            print(f"   {batch_name}: {batch_info['successful']}/{batch_info['states']} states, {batch_info['churches']:,} churches")
        
        return summary
    
    def run_complete_pipeline(self):
        """
        Run the complete national discovery pipeline
        """
        start_time = time.time()
        print("🚀 Starting Complete National Catholic Church Discovery Pipeline")
        print("=" * 70)
        print("📋 Processing 50 states in 5 batches of 10 states each")
        print("=" * 70)
        
        # Phase 1: County Discovery
        if not self.skip_county_discovery:
            print("\n📋 PHASE 1: County Discovery")
            print("-" * 40)
            self.discover_counties_for_all_batches()
        else:
            print("\n⏭️  Skipping county discovery (using existing configs)")
        
        # Phase 2: Church Discovery
        print("\n⛪ PHASE 2: Church Discovery")
        print("-" * 40)
        self.discover_churches_for_all_batches()
        
        # Phase 3: Generate Summary
        print("\n📊 PHASE 3: Generate Summary")
        print("-" * 40)
        self.generate_national_summary()
        
        # Calculate total time
        total_time = time.time() - start_time
        hours = int(total_time // 3600)
        minutes = int((total_time % 3600) // 60)
        seconds = int(total_time % 60)
        
        print("\n🎉 PIPELINE COMPLETE!")
        print("=" * 70)
        print(f"⏱️  Total time: {hours}h {minutes}m {seconds}s")
        print(f"📁 Results saved in: output/")
        print(f"🗺️  Maps saved in: output/maps/")
        print(f"📊 Summary: output/national_discovery_summary.json")

def main():
    parser = argparse.ArgumentParser(description='Complete National Catholic Church Discovery (5 batches of 10 states)')
    parser.add_argument('--workers', type=int, default=3, help='Number of parallel workers (default: 3)')
    parser.add_argument('--use-claude', action='store_true', help='Use Claude for church classification')
    parser.add_argument('--skip-county-discovery', action='store_true', help='Skip county discovery if configs exist')
    
    args = parser.parse_args()
    
    try:
        # Initialize and run pipeline
        pipeline = CompleteNationalDiscovery(
            max_workers=args.workers,
            use_claude=args.use_claude,
            skip_county_discovery=args.skip_county_discovery
        )
        
        pipeline.run_complete_pipeline()
        
    except KeyboardInterrupt:
        print("\n⚠️  Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 