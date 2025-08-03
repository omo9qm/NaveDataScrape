#!/usr/bin/env python3
"""
Consolidate Church Data
Copy the best JSON file for each state to a consolidated folder
"""

import os
import json
import glob
import shutil
from datetime import datetime

def consolidate_church_data():
    """Consolidate all church data into one folder"""
    print("📁 Consolidating church data files...")
    
    # Create consolidated folder
    consolidated_dir = "output/consolidated_data"
    os.makedirs(consolidated_dir, exist_ok=True)
    
    # Pattern to find all church data files
    pattern = "output/data/*_churches_discovered_*.json"
    all_files = glob.glob(pattern)
    
    # Group files by state
    state_files = {}
    for file_path in all_files:
        filename = os.path.basename(file_path)
        state_name = filename.split('_churches_discovered_')[0]
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Skip empty files (2 bytes = empty JSON array)
        if file_size <= 2:
            continue
            
        if state_name not in state_files or file_size > state_files[state_name]['size']:
            state_files[state_name] = {
                'path': file_path,
                'size': file_size,
                'filename': filename
            }
    
    # Copy best file for each state
    total_churches = 0
    consolidated_files = []
    
    for state_name, file_info in state_files.items():
        source_path = file_info['path']
        dest_filename = f"{state_name}_churches.json"
        dest_path = os.path.join(consolidated_dir, dest_filename)
        
        # Copy file
        shutil.copy2(source_path, dest_path)
        
        # Count churches in this file
        try:
            with open(source_path, 'r') as f:
                data = json.load(f)
                if isinstance(data, list):
                    church_count = len(data)
                elif isinstance(data, dict) and 'churches' in data:
                    church_count = len(data['churches'])
                else:
                    church_count = 0
        except:
            church_count = 0
        
        total_churches += church_count
        consolidated_files.append({
            'state': state_name,
            'churches': church_count,
            'file_size': file_info['size'],
            'filename': dest_filename
        })
        
        print(f"✅ {state_name.title()}: {church_count} churches ({file_info['size']:,} bytes)")
    
    # Create summary file
    summary = {
        'consolidation_date': datetime.now().isoformat(),
        'total_states': len(consolidated_files),
        'total_churches': total_churches,
        'states': consolidated_files
    }
    
    summary_path = os.path.join(consolidated_dir, 'summary.json')
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Print final summary
    print(f"\n🎉 CONSOLIDATION COMPLETE!")
    print(f"{'='*50}")
    print(f"📁 Consolidated folder: {consolidated_dir}")
    print(f"📊 Total states: {len(consolidated_files)}")
    print(f"⛪ Total churches: {total_churches:,}")
    print(f"📄 Summary file: summary.json")
    
    # Show top states
    sorted_states = sorted(consolidated_files, key=lambda x: x['churches'], reverse=True)
    print(f"\n🏆 Top 10 States:")
    for i, state in enumerate(sorted_states[:10]):
        print(f"  {i+1}. {state['state'].title()}: {state['churches']:,} churches")
    
    return consolidated_dir, total_churches

def create_consolidated_map():
    """Create a map using the consolidated data"""
    print("\n🗺️ Creating map from consolidated data...")
    
    consolidated_dir = "output/consolidated_data"
    
    # Load all consolidated files
    all_churches = []
    state_stats = {}
    
    for filename in os.listdir(consolidated_dir):
        if filename.endswith('_churches.json'):
            state_name = filename.replace('_churches.json', '')
            file_path = os.path.join(consolidated_dir, filename)
            
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                if isinstance(data, list):
                    churches = data
                elif isinstance(data, dict) and 'churches' in data:
                    churches = data['churches']
                else:
                    churches = []
                
                if churches:
                    print(f"✅ {state_name.title()}: {len(churches)} churches")
                    all_churches.extend(churches)
                    state_stats[state_name] = len(churches)
                    
            except Exception as e:
                print(f"❌ Error loading {filename}: {e}")
    
    # Create map
    import folium
    from folium import plugins
    
    # Create map centered on US
    national_map = folium.Map(
        location=[39.8283, -98.5795],
        zoom_start=4,
        tiles='OpenStreetMap'
    )
    
    # Create marker cluster
    marker_cluster = plugins.MarkerCluster().add_to(national_map)
    
    # Add churches to cluster
    for church in all_churches:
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
    
    # Save the map
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_filename = f"output/consolidated_national_map_{timestamp}.html"
    national_map.save(map_filename)
    
    print(f"✅ Consolidated map saved: {map_filename}")
    return map_filename

def main():
    """Main function to consolidate data"""
    print("🚀 Church Data Consolidation")
    print("=" * 40)
    
    # Consolidate data
    consolidated_dir, total_churches = consolidate_church_data()
    
    # Create map from consolidated data
    map_file = create_consolidated_map()
    
    print(f"\n🎉 ALL DONE!")
    print(f"📁 Consolidated data: {consolidated_dir}")
    print(f"🗺️ Map file: {map_file}")
    print(f"⛪ Total churches: {total_churches:,}")

if __name__ == "__main__":
    main() 