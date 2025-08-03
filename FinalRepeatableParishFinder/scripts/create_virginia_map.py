#!/usr/bin/env python3
"""
Create a map visualization of discovered Catholic churches in Virginia
"""

import json
import folium
from folium import plugins
import os
from datetime import datetime

def load_churches_data(filename):
    """Load churches data from JSON file"""
    with open(filename, 'r') as f:
        data = json.load(f)
    return data.get('churches', [])

def filter_virginia_churches(churches):
    """Filter to only include Virginia churches"""
    virginia_churches = []
    
    for church in churches:
        address = church.get('address', '').lower()
        
        # Check if it's actually in Virginia
        if ', va' in address or ', virginia' in address:
            virginia_churches.append(church)
        elif 'va ' in address and any(zip_code in address for zip_code in ['22', '23', '24']):
            virginia_churches.append(church)
    
    return virginia_churches

def create_virginia_map(churches):
    """Create an interactive map of Virginia Catholic churches"""
    
    # Virginia center coordinates
    virginia_center = [37.7693, -78.1700]
    
    # Create map centered on Virginia
    m = folium.Map(
        location=virginia_center,
        zoom_start=7,
        tiles='OpenStreetMap'
    )
    
    # Add different marker colors for different regions
    colors = {
        'Northern Virginia': 'red',
        'Central Virginia': 'blue', 
        'Eastern Virginia': 'green',
        'Western Virginia': 'purple',
        'Southwest Virginia': 'orange'
    }
    
    # Group churches by region
    regions = {
        'Northern Virginia': [],
        'Central Virginia': [],
        'Eastern Virginia': [],
        'Western Virginia': [],
        'Southwest Virginia': []
    }
    
    for church in churches:
        lat = church.get('latitude')
        lng = church.get('longitude')
        name = church.get('name', 'Unknown')
        address = church.get('address', 'No address')
        location = church.get('location', 'Unknown')
        location_type = church.get('location_type', 'Unknown')
        
        if lat and lng:
            # Determine region based on coordinates
            if lng > -77.5:  # Eastern Virginia
                region = 'Eastern Virginia'
            elif lat > 38.5:  # Northern Virginia
                region = 'Northern Virginia'
            elif lat < 37.0:  # Southwest Virginia
                region = 'Southwest Virginia'
            elif lng < -80.0:  # Western Virginia
                region = 'Western Virginia'
            else:  # Central Virginia
                region = 'Central Virginia'
            
            regions[region].append({
                'lat': lat,
                'lng': lng,
                'name': name,
                'address': address,
                'location': location,
                'location_type': location_type
            })
    
    # Add markers for each region
    for region, churches_in_region in regions.items():
        if churches_in_region:
            color = colors[region]
            
            # Create feature group for this region
            fg = folium.FeatureGroup(name=f"{region} ({len(churches_in_region)} churches)")
            
            for church in churches_in_region:
                # Create popup content
                popup_content = f"""
                <div style="width: 300px;">
                    <h4>{church['name']}</h4>
                    <p><strong>Address:</strong> {church['address']}</p>
                    <p><strong>Location:</strong> {church['location']} {church['location_type']}</p>
                    <p><strong>Region:</strong> {region}</p>
                </div>
                """
                
                # Add marker
                folium.Marker(
                    location=[church['lat'], church['lng']],
                    popup=folium.Popup(popup_content, max_width=350),
                    tooltip=church['name'],
                    icon=folium.Icon(color=color, icon='church', prefix='fa')
                ).add_to(fg)
            
            fg.add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    # Add fullscreen option
    plugins.Fullscreen().add_to(m)
    
    # Add minimap
    minimap = plugins.MiniMap()
    m.add_child(minimap)
    
    return m

def main():
    """Main function to create the map"""
    
    # Find the most recent discovery file
    output_dir = 'output'
    discovery_files = [f for f in os.listdir(output_dir) if f.startswith('virginia_churches_discovered_') and f.endswith('.json')]
    
    if not discovery_files:
        print("❌ No discovery files found in output directory")
        return
    
    # Use the most recent file
    latest_file = sorted(discovery_files)[-1]
    filepath = os.path.join(output_dir, latest_file)
    
    print(f"📁 Loading churches from: {filepath}")
    
    # Load and filter churches
    all_churches = load_churches_data(filepath)
    virginia_churches = filter_virginia_churches(all_churches)
    
    print(f"📊 Total churches found: {len(all_churches)}")
    print(f"📍 Virginia churches: {len(virginia_churches)}")
    print(f"🚫 Filtered out: {len(all_churches) - len(virginia_churches)} non-Virginia churches")
    
    # Create map
    print("🗺️ Creating Virginia Catholic churches map...")
    m = create_virginia_map(virginia_churches)
    
    # Save map
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_filename = f"output/virginia_catholic_churches_map_{timestamp}.html"
    m.save(map_filename)
    
    print(f"✅ Map saved to: {map_filename}")
    print(f"🌐 Open the HTML file in your browser to view the interactive map")
    
    # Print summary by region
    print("\n📈 Regional Summary:")
    virginia_center = [37.7693, -78.1700]
    regions = {
        'Northern Virginia': [],
        'Central Virginia': [],
        'Eastern Virginia': [],
        'Western Virginia': [],
        'Southwest Virginia': []
    }
    
    for church in virginia_churches:
        lat = church.get('latitude')
        lng = church.get('longitude')
        
        if lat and lng:
            if lng > -77.5:
                regions['Eastern Virginia'].append(church)
            elif lat > 38.5:
                regions['Northern Virginia'].append(church)
            elif lat < 37.0:
                regions['Southwest Virginia'].append(church)
            elif lng < -80.0:
                regions['Western Virginia'].append(church)
            else:
                regions['Central Virginia'].append(church)
    
    for region, churches in regions.items():
        print(f"   {region}: {len(churches)} churches")

if __name__ == "__main__":
    main() 