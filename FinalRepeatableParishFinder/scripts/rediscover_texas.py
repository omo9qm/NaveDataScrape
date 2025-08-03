#!/usr/bin/env python3
"""
Rediscover Catholic Churches for Texas
Replaces the old incomplete dataset with a fresh discovery
"""

import os
import json
import glob
from datetime import datetime
import sys
from tqdm import tqdm

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_discovery import EnhancedChurchDiscovery
from state_config import StateConfig

def remove_old_texas_data():
    """Remove old Texas church data files"""
    print("🗑️ Removing old Texas data files...")
    
    pattern = "output/data/texas_churches_discovered_*.json"
    old_files = glob.glob(pattern)
    
    for file_path in old_files:
        try:
            os.remove(file_path)
            print(f"✅ Removed: {os.path.basename(file_path)}")
        except Exception as e:
            print(f"❌ Error removing {file_path}: {e}")

def discover_texas_churches():
    """Discover churches for Texas"""
    print("🔍 Starting Texas church discovery...")
    
    # Load Texas configuration
    state_config = StateConfig('texas')
    
    # Create discovery instance
    discovery = EnhancedChurchDiscovery('texas', state_config)
    
    # Get comprehensive locations
    locations = discovery.get_comprehensive_locations()
    print(f"📍 Found {len(locations)} unique locations to search")
    
    # Discover churches with progress bar
    print("⛪ Discovering churches...")
    churches = discovery.discover_churches()
    
    print(f"⛪ Discovered {len(churches)} churches in Texas")
    
    return churches

def save_texas_data(churches):
    """Save Texas church data"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"output/data/texas_churches_discovered_{timestamp}.json"
    
    # Ensure output directory exists
    os.makedirs("output/data", exist_ok=True)
    
    # Save churches
    with open(filename, 'w') as f:
        json.dump(churches, f, indent=2)
    
    print(f"💾 Saved Texas data: {filename}")
    return filename

def create_texas_map(churches, data_file):
    """Create a map for Texas churches"""
    print("🗺️ Creating Texas church map...")
    
    import folium
    from folium import plugins
    
    # Create map centered on Texas
    texas_map = folium.Map(
        location=[31.9686, -99.9018],
        zoom_start=6,
        tiles='OpenStreetMap'
    )
    
    # Create marker cluster
    marker_cluster = plugins.MarkerCluster().add_to(texas_map)
    
    # Add churches to map with progress bar
    print("🗺️ Adding churches to map...")
    for church in tqdm(churches, desc="Adding churches to map"):
        try:
            lat = church.get('latitude')
            lng = church.get('longitude')
            name = church.get('name', 'Unknown Church')
            address = church.get('address', 'No address')
            location = church.get('location', 'Unknown')
            
            if lat and lng:
                # Create popup content
                popup_content = f"""
                <div style="width: 250px;">
                    <h4>{name}</h4>
                    <p><strong>Address:</strong> {address}</p>
                    <p><strong>Location:</strong> {location}</p>
                    <p><strong>Phone:</strong> {church.get('phone', 'N/A')}</p>
                    <p><strong>Website:</strong> {church.get('website', 'N/A')}</p>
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
    folium.LayerControl().add_to(texas_map)
    
    # Add fullscreen option
    plugins.Fullscreen().add_to(texas_map)
    
    # Save the map
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_filename = f"output/texas_catholic_churches_{timestamp}.html"
    texas_map.save(map_filename)
    
    print(f"✅ Texas map saved: {map_filename}")
    return map_filename

def main():
    """Main function to rediscover Texas churches"""
    print("🚀 Texas Church Rediscovery")
    print("=" * 40)
    
    # Remove old data
    remove_old_texas_data()
    
    # Discover churches
    churches = discover_texas_churches()
    
    if not churches:
        print("❌ No churches found for Texas")
        return
    
    # Save data
    data_file = save_texas_data(churches)
    
    # Create map
    map_file = create_texas_map(churches, data_file)
    
    # Print summary
    print(f"\n🎉 TEXAS REDISCOVERY COMPLETE!")
    print(f"{'='*40}")
    print(f"⛪ Churches Found: {len(churches)}")
    print(f"💾 Data File: {data_file}")
    print(f"🗺️ Map File: {map_file}")
    
    # Show some sample churches
    print(f"\n📋 Sample Churches:")
    for i, church in enumerate(churches[:5]):
        print(f"  {i+1}. {church.get('name', 'Unknown')} - {church.get('address', 'No address')}")
    
    if len(churches) > 5:
        print(f"  ... and {len(churches) - 5} more churches")

if __name__ == "__main__":
    main() 