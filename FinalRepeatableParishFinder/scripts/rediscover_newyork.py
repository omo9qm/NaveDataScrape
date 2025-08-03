#!/usr/bin/env python3
"""
Rediscover New York Catholic Churches
Enhanced discovery with improved strategies and data validation
"""

import os
import json
from datetime import datetime
from tqdm import tqdm
import folium
from folium import plugins

# Import our discovery modules
from enhanced_discovery import EnhancedChurchDiscovery
from state_config import StateConfig

def remove_old_newyork_data():
    """Remove old New York data files"""
    import glob
    
    # Remove old data files
    old_files = glob.glob("output/data/new_york_churches_discovered_*.json")
    for file in old_files:
        try:
            os.remove(file)
            print(f"🗑️ Removed old file: {file}")
        except Exception as e:
            print(f"⚠️ Could not remove {file}: {e}")
    
    # Remove old map files
    old_maps = glob.glob("output/new_york_catholic_churches_*.html")
    for map_file in old_maps:
        try:
            os.remove(map_file)
            print(f"🗑️ Removed old map: {map_file}")
        except Exception as e:
            print(f"⚠️ Could not remove {map_file}: {e}")

def enhance_newyork_config():
    """Enhance New York configuration with additional search strategies"""
    print("🔧 Enhancing New York configuration...")
    
    # Load existing config
    state_config = StateConfig('new_york')
    
    # Add additional search terms for New York
    additional_terms = [
        "Catholic Church",
        "Roman Catholic Church", 
        "Parish",
        "St. Mary's",
        "St. Patrick's",
        "St. Joseph's",
        "St. Anthony's",
        "St. Francis",
        "Our Lady of",
        "Sacred Heart",
        "Holy Family",
        "Immaculate Conception",
        "St. Peter's",
        "St. Paul's",
        "St. John's",
        "St. Michael's",
        "St. Thomas",
        "St. Andrew's",
        "St. James",
        "St. Luke's",
        "St. Mark's",
        "St. Matthew's",
        "St. Stephen's",
        "St. Vincent's",
        "St. Charles",
        "St. Edward's",
        "St. Elizabeth's",
        "St. Ann's",
        "St. Agnes",
        "St. Cecilia's",
        "St. Clare's",
        "St. Dominic's",
        "St. Ignatius",
        "St. Lawrence",
        "St. Leo's",
        "St. Martin's",
        "St. Nicholas",
        "St. Philip's",
        "St. Rita's",
        "St. Rose's",
        "St. Teresa's",
        "St. Therese",
        "St. Timothy's",
        "St. William's",
        "St. Xavier's",
        "St. Zachary's"
    ]
    
    # Add to existing terms
    existing_terms = state_config.get_search_terms()
    enhanced_terms = list(set(existing_terms + additional_terms))
    
    # Update config
    state_config.update_search_terms(enhanced_terms)
    
    print(f"✅ Enhanced New York config with {len(additional_terms)} additional search terms")
    return state_config

def discover_newyork_churches():
    """Discover Catholic churches in New York with enhanced strategies"""
    print("🗽 DISCOVERING NEW YORK CATHOLIC CHURCHES")
    print("=" * 50)
    
    # Load New York configuration
    state_config = StateConfig('new_york')
    
    # Check for Claude API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        raise ValueError("ANTHROPIC_API_KEY environment variable is required")
    
    # Create discovery instance with Claude enabled
    discovery = EnhancedChurchDiscovery('new_york', use_claude=True)
    
    # Get comprehensive locations
    locations = discovery.get_comprehensive_locations()
    print(f"📍 Found {len(locations)} unique locations to search")
    
    # Discover churches with progress bar and 3 workers (to avoid rate limits)
    print("⛪ Discovering churches with 3 workers...")
    churches = discovery.discover_churches(max_workers=3)
    
    print(f"⛪ Discovered {len(churches)} churches in New York")
    
    return churches

def save_newyork_data(churches):
    """Save New York church data"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"output/data/new_york_churches_discovered_{timestamp}.json"
    
    # Ensure output directory exists
    os.makedirs("output/data", exist_ok=True)
    
    # Save churches
    with open(filename, 'w') as f:
        json.dump(churches, f, indent=2)
    
    print(f"💾 Saved New York data: {filename}")
    return filename

def create_newyork_map(churches, data_file):
    """Create a map for New York churches"""
    print("🗺️ Creating New York church map...")
    
    import folium
    from folium import plugins
    
    # Create map centered on New York
    ny_map = folium.Map(
        location=[42.1657, -74.9481],
        zoom_start=6,
        tiles='OpenStreetMap'
    )
    
    # Create marker cluster
    marker_cluster = plugins.MarkerCluster().add_to(ny_map)
    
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
    folium.LayerControl().add_to(ny_map)
    
    # Add fullscreen option
    plugins.Fullscreen().add_to(ny_map)
    
    # Save the map
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_filename = f"output/new_york_catholic_churches_{timestamp}.html"
    ny_map.save(map_filename)
    
    print(f"✅ New York map saved: {map_filename}")
    return map_filename

def main():
    """Main function to rediscover New York churches"""
    print("🚀 NEW YORK CATHOLIC CHURCH REDISCOVERY")
    print("=" * 60)
    
    try:
        # Step 1: Clean up old data
        remove_old_newyork_data()
        
        # Step 2: Enhance configuration
        enhance_newyork_config()
        
        # Step 3: Discover churches
        churches = discover_newyork_churches()
        
        if not churches:
            print("❌ No churches discovered")
            return
        
        # Step 4: Save data
        data_file = save_newyork_data(churches)
        
        # Step 5: Create map
        map_file = create_newyork_map(churches, data_file)
        
        # Step 6: Summary
        print("\n" + "=" * 60)
        print("✅ NEW YORK REDISCOVERY COMPLETE")
        print(f"📊 Churches discovered: {len(churches)}")
        print(f"💾 Data saved: {data_file}")
        print(f"🗺️ Map created: {map_file}")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error during New York rediscovery: {e}")
        raise

if __name__ == "__main__":
    main() 