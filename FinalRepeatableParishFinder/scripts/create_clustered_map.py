#!/usr/bin/env python3
"""
Create Clustered National Catholic Church Map
Uses marker clustering to handle large numbers of churches efficiently
"""

import os
import json
import glob
from datetime import datetime
import folium
from folium import plugins

def load_best_church_data():
    """
    Load the best church data file for each state
    """
    print("🔍 Loading best church data for each state...")
    
    pattern = "output/data/*_churches_discovered_*.json"
    state_files = glob.glob(pattern)
    
    # Group by state and keep the largest file (most churches)
    state_best_files = {}
    for file_path in state_files:
        filename = os.path.basename(file_path)
        state_name = filename.split('_churches_discovered_')[0]
        
        # Get file size to find the best one
        file_size = os.path.getsize(file_path)
        if state_name not in state_best_files or file_size > state_best_files[state_name]['size']:
            state_best_files[state_name] = {'path': file_path, 'size': file_size}
    
    all_churches = []
    state_stats = {}
    
    # Load the best file for each state
    for state_name, file_info in state_best_files.items():
        try:
            with open(file_info['path'], 'r') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                churches = data
            elif isinstance(data, dict) and 'churches' in data:
                churches = data['churches']
            else:
                continue
            
            if churches:
                print(f"✅ {state_name.title()}: {len(churches)} churches")
                all_churches.extend(churches)
                state_stats[state_name] = len(churches)
            else:
                print(f"⚠️ {state_name.title()}: No churches")
                state_stats[state_name] = 0
                
        except Exception as e:
            print(f"❌ Error loading {state_name}: {e}")
    
    print(f"📊 Total churches loaded: {len(all_churches)}")
    print(f"📊 States with churches: {len([s for s in state_stats.values() if s > 0])}")
    
    return all_churches, state_stats

def create_clustered_map(churches, state_stats):
    """
    Create a clustered map with all churches
    """
    print("🗺️ Creating clustered national map...")
    
    # Create map centered on US
    national_map = folium.Map(
        location=[39.8283, -98.5795],
        zoom_start=4,
        tiles='OpenStreetMap'
    )
    
    # Create marker cluster
    marker_cluster = plugins.MarkerCluster().add_to(national_map)
    
    # Add churches to cluster
    for church in churches:
        try:
            lat = church.get('latitude')
            lng = church.get('longitude')
            name = church.get('name', 'Unknown Church')
            address = church.get('address', 'No address')
            state = church.get('state', 'Unknown')
            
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
                
                # Add marker to cluster
                folium.Marker(
                    location=[lat, lng],
                    popup=folium.Popup(popup_content, max_width=300),
                    icon=folium.Icon(color='red', icon='church', prefix='fa'),
                    tooltip=name
                ).add_to(marker_cluster)
                
        except Exception as e:
            print(f"⚠️ Error adding church {church.get('name', 'Unknown')}: {e}")
    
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
    map_filename = f"output/national_catholic_churches_clustered_{timestamp}.html"
    national_map.save(map_filename)
    
    print(f"✅ Clustered map saved: {map_filename}")
    return map_filename

def create_state_summary_map(churches, state_stats):
    """
    Create a map showing state-level summary with circles
    """
    print("🗺️ Creating state summary map...")
    
    # Create map
    summary_map = folium.Map(
        location=[39.8283, -98.5795],
        zoom_start=4,
        tiles='OpenStreetMap'
    )
    
    # State centers (approximate)
    state_centers = {
        'AL': [32.3182, -86.9023], 'AK': [63.5887, -154.4931], 'AZ': [33.7298, -111.4312],
        'AR': [34.9697, -92.3731], 'CA': [36.7783, -119.4179], 'CO': [39.5501, -105.7821],
        'CT': [41.6032, -73.0877], 'DE': [39.3185, -75.5071], 'FL': [27.6648, -81.5158],
        'GA': [32.1656, -82.9001], 'HI': [19.8968, -155.5828], 'ID': [44.2405, -114.4788],
        'IL': [40.3495, -88.9861], 'IN': [39.8494, -86.2583], 'IA': [42.0329, -93.4718],
        'KS': [38.5266, -96.7265], 'KY': [37.6681, -84.6701], 'LA': [31.1695, -91.8678],
        'ME': [44.6939, -69.3819], 'MD': [39.0639, -76.8021], 'MA': [42.2304, -71.5301],
        'MI': [44.3148, -85.6024], 'MN': [46.7296, -94.6859], 'MS': [32.7416, -89.6787],
        'MO': [38.4561, -92.2884], 'MT': [46.8797, -110.3626], 'NE': [41.4925, -99.9018],
        'NV': [38.8026, -116.4194], 'NH': [43.1939, -71.5724], 'NJ': [40.0583, -74.4057],
        'NM': [34.5199, -105.8701], 'NY': [42.1657, -74.9481], 'NC': [35.7596, -79.0193],
        'ND': [47.5515, -101.0020], 'OH': [40.4173, -82.9071], 'OK': [35.0078, -97.0929],
        'OR': [44.5720, -122.0709], 'PA': [40.5908, -77.2098], 'RI': [41.6809, -71.5118],
        'SC': [33.8569, -80.9450], 'SD': [44.2998, -99.4388], 'TN': [35.7478, -86.6923],
        'TX': [31.9686, -99.9018], 'UT': [39.3210, -111.0937], 'VT': [44.0459, -72.7107],
        'VA': [37.4316, -78.6569], 'WA': [47.7511, -120.7401], 'WV': [38.5976, -80.4549],
        'WI': [44.2685, -89.6165], 'WY': [42.7475, -107.2085]
    }
    
    # Add circles for each state
    for state, count in state_stats.items():
        if count > 0 and state in state_centers:
            center = state_centers[state]
            
            # Circle size based on church count
            radius = min(max(count * 100, 5000), 100000)  # Between 5km and 100km
            
            # Color based on church count
            if count > 1000:
                color = 'red'
            elif count > 500:
                color = 'orange'
            elif count > 100:
                color = 'yellow'
            else:
                color = 'green'
            
            # Add circle
            folium.Circle(
                location=center,
                radius=radius,
                popup=f"<b>{state}</b><br>{count:,} churches",
                color=color,
                fill=True,
                fillOpacity=0.3
            ).add_to(summary_map)
    
    # Add layer control
    folium.LayerControl().add_to(summary_map)
    
    # Save the map
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_filename = f"output/national_catholic_churches_summary_{timestamp}.html"
    summary_map.save(map_filename)
    
    print(f"✅ Summary map saved: {map_filename}")
    return map_filename

def main():
    """Main function to create optimized maps"""
    print("🚀 Creating Optimized National Catholic Church Maps")
    print("=" * 50)
    
    # Load church data
    churches, state_stats = load_best_church_data()
    
    if not churches:
        print("❌ No churches found")
        return
    
    # Create clustered map
    clustered_map = create_clustered_map(churches, state_stats)
    
    # Create summary map
    summary_map = create_state_summary_map(churches, state_stats)
    
    # Print summary
    total_churches = len(churches)
    states_with_churches = len([s for s in state_stats.values() if s > 0])
    
    print(f"\n🎉 MAP CREATION COMPLETE!")
    print(f"{'='*50}")
    print(f"📊 Total Churches: {total_churches:,}")
    print(f"🌍 States with Churches: {states_with_churches}")
    print(f"🗺️ Clustered Map: {clustered_map}")
    print(f"📈 Summary Map: {summary_map}")
    print(f"\n💡 The clustered map groups nearby churches together for better performance!")

if __name__ == "__main__":
    main() 