#!/usr/bin/env python3
"""
Create National Catholic Church Map
Combines all state church data into a single interactive national map
"""

import os
import json
import glob
from datetime import datetime
import folium
from folium import plugins

def load_all_state_data():
    """
    Load all state church data from the output directory
    
    Returns:
        dict: Combined data with all churches from all states
    """
    print("🔍 Loading all state church data...")
    
    all_churches = []
    state_stats = {}
    
    # Find all state church files
    pattern = "output/data/*_churches_discovered_*.json"
    state_files = glob.glob(pattern)
    
    print(f"📁 Found {len(state_files)} state data files")
    
    for file_path in state_files:
        try:
            # Extract state name from filename
            filename = os.path.basename(file_path)
            state_name = filename.split('_churches_discovered_')[0]
            
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Handle different data formats
            if isinstance(data, list):
                # Direct list of churches
                churches = data
            elif isinstance(data, dict) and 'churches' in data:
                # Dictionary with churches list
                churches = data['churches']
            else:
                print(f"⚠️ Unknown data format in {filename}")
                continue
            
            if churches:
                print(f"✅ {state_name.title()}: {len(churches)} churches")
                all_churches.extend(churches)
                state_stats[state_name] = len(churches)
            else:
                print(f"⚠️ {state_name.title()}: No churches found")
                state_stats[state_name] = 0
                
        except Exception as e:
            print(f"❌ Error loading {file_path}: {e}")
    
    print(f"\n📊 Total churches loaded: {len(all_churches)}")
    print(f"📊 States with churches: {len([s for s in state_stats.values() if s > 0])}")
    
    return all_churches, state_stats

def create_national_map(churches, state_stats):
    """
    Create a national map with all Catholic churches
    
    Args:
        churches (list): List of all church data
        state_stats (dict): Statistics by state
        
    Returns:
        str: Path to the created map file
    """
    print("🗺️ Creating national map...")
    
    # Create a map centered on the US
    national_map = folium.Map(
        location=[39.8283, -98.5795],  # Center of US
        zoom_start=4,
        tiles='OpenStreetMap'
    )
    
    # Add different colors for different states
    import random
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 
              'beige', 'darkblue', 'darkgreen', 'cadetblue', 'darkpurple', 'white', 
              'pink', 'lightblue', 'lightgreen', 'gray', 'black', 'lightgray']
    
    # Group churches by state
    churches_by_state = {}
    for church in churches:
        state = church.get('state', 'Unknown')
        if state not in churches_by_state:
            churches_by_state[state] = []
        churches_by_state[state].append(church)
    
    # Create feature groups for each state
    for i, (state, state_churches) in enumerate(churches_by_state.items()):
        color = colors[i % len(colors)]
        
        # Create feature group for this state
        fg = folium.FeatureGroup(name=f"{state} ({len(state_churches)} churches)")
        
        for church in state_churches:
            try:
                lat = church.get('latitude')
                lng = church.get('longitude')
                name = church.get('name', 'Unknown Church')
                address = church.get('address', 'No address')
                
                if lat and lng:
                    # Create popup content
                    popup_content = f"""
                    <div style="width: 250px;">
                        <h4>{name}</h4>
                        <p><strong>Address:</strong> {address}</p>
                        <p><strong>State:</strong> {state}</p>
                        <p><strong>Location:</strong> {church.get('location', 'Unknown')}</p>
                    </div>
                    """
                    
                    # Add marker
                    folium.Marker(
                        location=[lat, lng],
                        popup=folium.Popup(popup_content, max_width=300),
                        icon=folium.Icon(color=color, icon='church', prefix='fa'),
                        tooltip=name
                    ).add_to(fg)
                    
            except Exception as e:
                print(f"⚠️ Error adding church {church.get('name', 'Unknown')}: {e}")
        
        # Add feature group to map
        fg.add_to(national_map)
    
    # Add layer control
    folium.LayerControl().add_to(national_map)
    
    # Add fullscreen option
    plugins.Fullscreen().add_to(national_map)
    
    # Add minimap
    minimap = plugins.MiniMap()
    national_map.add_child(minimap)
    
    # Add measure tool
    plugins.MeasureControl(position='bottomleft').add_to(national_map)
    
    # Save the map
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_filename = f"output/national_catholic_churches_map_{timestamp}.html"
    national_map.save(map_filename)
    
    print(f"✅ National map saved: {map_filename}")
    return map_filename

def create_summary_report(churches, state_stats):
    """
    Create a summary report of the national discovery
    
    Args:
        churches (list): List of all church data
        state_stats (dict): Statistics by state
    """
    print("📊 Creating summary report...")
    
    total_churches = len(churches)
    states_with_churches = len([s for s in state_stats.values() if s > 0])
    total_states = len(state_stats)
    
    # Top states by church count
    top_states = sorted(state_stats.items(), key=lambda x: x[1], reverse=True)[:10]
    
    # Create summary
    summary = {
        'timestamp': datetime.now().isoformat(),
        'total_churches': total_churches,
        'total_states': total_states,
        'states_with_churches': states_with_churches,
        'states_without_churches': total_states - states_with_churches,
        'average_churches_per_state': total_churches / states_with_churches if states_with_churches > 0 else 0,
        'top_states': dict(top_states),
        'state_breakdown': state_stats,
        'discovery_summary': {
            'total_locations_searched': len(set(c.get('location', '') for c in churches if c.get('location'))),
            'churches_with_websites': len([c for c in churches if c.get('website')]),
            'churches_with_phones': len([c for c in churches if c.get('phone')]),
            'churches_with_ratings': len([c for c in churches if c.get('rating') and c.get('rating') != 'N/A'])
        }
    }
    
    # Save summary
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_filename = f"output/national_summary_{timestamp}.json"
    
    with open(summary_filename, 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Print summary
    print(f"\n🎉 NATIONAL DISCOVERY SUMMARY")
    print(f"{'='*50}")
    print(f"Total Churches Found: {total_churches:,}")
    print(f"States with Churches: {states_with_churches}/{total_states}")
    print(f"Average per State: {total_churches / states_with_churches if states_with_churches > 0 else 0:.1f}")
    
    print(f"\n🏆 TOP 10 STATES:")
    for i, (state, count) in enumerate(top_states, 1):
        print(f"  {i:2d}. {state.title()}: {count:,} churches")
    
    print(f"\n📁 Summary saved: {summary_filename}")
    
    return summary_filename

def main():
    """Main function to create national map"""
    print("🚀 Creating National Catholic Church Map")
    print("=" * 50)
    
    # Load all state data
    churches, state_stats = load_all_state_data()
    
    if not churches:
        print("❌ No churches found in any state data files")
        return
    
    # Create national map
    map_file = create_national_map(churches, state_stats)
    
    # Create summary report
    summary_file = create_summary_report(churches, state_stats)
    
    print(f"\n🎉 NATIONAL MAP CREATION COMPLETE!")
    print(f"{'='*50}")
    print(f"🗺️ Map: {map_file}")
    print(f"📊 Summary: {summary_file}")
    print(f"📈 Total Churches: {len(churches):,}")
    print(f"🌍 States: {len([s for s in state_stats.values() if s > 0])}")

if __name__ == "__main__":
    main() 