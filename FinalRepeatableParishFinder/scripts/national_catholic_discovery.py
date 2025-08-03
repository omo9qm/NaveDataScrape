#!/usr/bin/env python3
"""
National Catholic Church Discovery
Discovers Catholic churches in all 50 US states
"""

import os
import sys
import json
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_discovery import EnhancedChurchDiscovery
from universal_church_mapper import UniversalChurchMapper

# All 50 US states with their abbreviations
US_STATES = {
    'alabama': 'AL', 'alaska': 'AK', 'arizona': 'AZ', 'arkansas': 'AR', 'california': 'CA',
    'colorado': 'CO', 'connecticut': 'CT', 'delaware': 'DE', 'florida': 'FL', 'georgia': 'GA',
    'hawaii': 'HI', 'idaho': 'ID', 'illinois': 'IL', 'indiana': 'IN', 'iowa': 'IA',
    'kansas': 'KS', 'kentucky': 'KY', 'louisiana': 'LA', 'maine': 'ME', 'maryland': 'MD',
    'massachusetts': 'MA', 'michigan': 'MI', 'minnesota': 'MN', 'mississippi': 'MS', 'missouri': 'MO',
    'montana': 'MT', 'nebraska': 'NE', 'nevada': 'NV', 'new_hampshire': 'NH', 'new_jersey': 'NJ',
    'new_mexico': 'NM', 'new_york': 'NY', 'north_carolina': 'NC', 'north_dakota': 'ND', 'ohio': 'OH',
    'oklahoma': 'OK', 'oregon': 'OR', 'pennsylvania': 'PA', 'rhode_island': 'RI', 'south_carolina': 'SC',
    'south_dakota': 'SD', 'tennessee': 'TN', 'texas': 'TX', 'utah': 'UT', 'vermont': 'VT',
    'virginia': 'VA', 'washington': 'WA', 'west_virginia': 'WV', 'wisconsin': 'WI', 'wyoming': 'WY'
}

class NationalCatholicDiscovery:
    def __init__(self, max_workers=3, use_claude=False):
        """
        Initialize national discovery
        
        Args:
            max_workers (int): Number of parallel workers
            use_claude (bool): Whether to use Claude for classification
        """
        self.max_workers = max_workers
        self.use_claude = use_claude
        self.results = {}
        self.lock = threading.Lock()
        
        # Create output directories
        os.makedirs('output', exist_ok=True)
        os.makedirs('output/maps', exist_ok=True)
        os.makedirs('output/data', exist_ok=True)
        
    def discover_state(self, state_code):
        """
        Discover Catholic churches in a single state
        
        Args:
            state_code (str): State code (e.g., 'california')
            
        Returns:
            dict: Results summary
        """
        try:
            print(f"🚀 Starting discovery for {state_code.title()}")
            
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
                'error': str(e),
                'success': False
            }
    
    def discover_all_states(self, states_to_process=None):
        """
        Discover Catholic churches in all states or specified states
        
        Args:
            states_to_process (list): List of state codes to process (None for all)
        """
        if states_to_process is None:
            states_to_process = list(US_STATES.keys())
        
        print(f"🗺️ NATIONAL CATHOLIC CHURCH DISCOVERY")
        print(f"📋 Processing {len(states_to_process)} states")
        print(f"🔧 Using {self.max_workers} parallel workers")
        print(f"🤖 Claude classification: {'Yes' if self.use_claude else 'No'}")
        print("=" * 60)
        
        start_time = time.time()
        
        # Process states in parallel
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_state = {
                executor.submit(self.discover_state, state): state 
                for state in states_to_process
            }
            
            # Collect results
            for future in as_completed(future_to_state):
                state = future_to_state[future]
                try:
                    result = future.result()
                    with self.lock:
                        self.results[state] = result
                except Exception as e:
                    print(f"❌ {state.title()}: Unexpected error - {e}")
                    with self.lock:
                        self.results[state] = {
                            'state': state,
                            'churches_found': 0,
                            'error': str(e),
                            'success': False
                        }
        
        # Generate summary
        self._generate_summary()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\n⏱️ Total time: {duration:.2f} seconds")
        print(f"📊 Average time per state: {duration/len(states_to_process):.2f} seconds")
    
    def _generate_summary(self):
        """Generate summary report"""
        successful_states = [r for r in self.results.values() if r['success']]
        failed_states = [r for r in self.results.values() if not r['success']]
        
        total_churches = sum(r['churches_found'] for r in successful_states)
        
        print(f"\n📊 NATIONAL DISCOVERY SUMMARY")
        print("=" * 60)
        print(f"✅ Successful states: {len(successful_states)}")
        print(f"❌ Failed states: {len(failed_states)}")
        print(f"🏛️ Total churches found: {total_churches:,}")
        print(f"📈 Average churches per state: {total_churches/len(successful_states):.1f}")
        
        # Top states by church count
        top_states = sorted(successful_states, key=lambda x: x['churches_found'], reverse=True)[:10]
        print(f"\n🏆 TOP 10 STATES BY CHURCH COUNT:")
        for i, state in enumerate(top_states, 1):
            print(f"  {i:2d}. {state['state'].title()}: {state['churches_found']:,} churches")
        
        # Failed states
        if failed_states:
            print(f"\n❌ FAILED STATES:")
            for state in failed_states:
                print(f"  - {state['state'].title()}: {state['error']}")
        
        # Save summary
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_states': len(self.results),
            'successful_states': len(successful_states),
            'failed_states': len(failed_states),
            'total_churches': total_churches,
            'results': self.results
        }
        
        with open('output/national_discovery_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n💾 Summary saved to: output/national_discovery_summary.json")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Discover Catholic churches in all US states')
    parser.add_argument('--states', nargs='+', help='Specific states to process (e.g., california texas)')
    parser.add_argument('--workers', type=int, default=3, help='Number of parallel workers')
    parser.add_argument('--claude', action='store_true', help='Use Claude for classification')
    
    args = parser.parse_args()
    
    # Initialize discovery
    discovery = NationalCatholicDiscovery(
        max_workers=args.workers,
        use_claude=args.claude
    )
    
    # Process states
    discovery.discover_all_states(args.states)

if __name__ == "__main__":
    main() 