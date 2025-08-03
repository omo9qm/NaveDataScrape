#!/usr/bin/env python3
"""
Universal Church Map Generator
Creates interactive maps for Catholic churches discovered in any state
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
import folium
from folium import plugins
import pandas as pd

# State center coordinates and zoom levels
STATE_CONFIGS = {
    'virginia': {
        'center': [37.4316, -78.6569],
        'zoom': 7,
        'regions': {
            'Northern Virginia': 'red',
            'Central Virginia': 'blue', 
            'Eastern Virginia': 'green',
            'Western Virginia': 'purple',
            'Southwest Virginia': 'orange',
            'Shenandoah Valley': 'darkred'
        }
    },
    'pennsylvania': {
        'center': [40.5908, -77.2098],
        'zoom': 7,
        'regions': {
            'Eastern Pennsylvania': 'red',
            'Central Pennsylvania': 'blue',
            'Western Pennsylvania': 'green',
            'Northern Pennsylvania': 'purple',
            'Southern Pennsylvania': 'orange'
        }
    },
    'maryland': {
        'center': [39.0458, -76.6413],
        'zoom': 8,
        'regions': {
            'Eastern Shore': 'red',
            'Central Maryland': 'blue',
            'Western Maryland': 'green',
            'Southern Maryland': 'purple'
        }
    },
    'new_york': {
        'center': [42.1657, -74.9481],
        'zoom': 6,
        'regions': {
            'Upstate New York': 'red',
            'Western New York': 'blue',
            'Central New York': 'green',
            'Eastern New York': 'purple',
            'Long Island': 'orange',
            'New York City': 'darkred'
        }
    },
    'california': {
        'center': [36.7783, -119.4179],
        'zoom': 6,
        'regions': {
            'Northern California': 'red',
            'Central California': 'blue',
            'Southern California': 'green',
            'Bay Area': 'purple',
            'Central Valley': 'orange'
        }
    },
    'texas': {
        'center': [31.9686, -99.9018],
        'zoom': 6,
        'regions': {
            'North Texas': 'red',
            'Central Texas': 'blue',
            'East Texas': 'green',
            'West Texas': 'purple',
            'South Texas': 'orange',
            'Panhandle': 'darkred'
        }
    },
    'florida': {
        'center': [27.6648, -81.5158],
        'zoom': 7,
        'regions': {
            'North Florida': 'red',
            'Central Florida': 'blue',
            'South Florida': 'green',
            'Panhandle': 'purple',
            'Gulf Coast': 'orange'
        }
    }
}

class UniversalChurchMapper:
    def __init__(self):
        """Initialize the universal church mapper"""
        self.state_configs = STATE_CONFIGS
        
    def load_church_data(self, file_path):
        """Load church data from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return None
    
    def get_state_config(self, state_code):
        """Get configuration for a specific state"""
        state_code_lower = state_code.lower().replace(' ', '_')
        
        # Try exact match first
        if state_code_lower in self.state_configs:
            return self.state_configs[state_code_lower]
        
        # Try partial matches
        for key, config in self.state_configs.items():
            if state_code_lower in key or key in state_code_lower:
                return config
        
        # Default configuration for unknown states
        return {
            'center': [39.8283, -98.5795],  # US center
            'zoom': 5,
            'regions': {}
        }
    
    def create_church_map(self, church_data, output_file=None, custom_title=None):
        """
        Create an interactive map of churches for any state
        
        Args:
            church_data (dict): Church data from discovery script
            output_file (str): Output HTML file path
            custom_title (str): Custom title for the map
            
        Returns:
            str: Path to the generated map file
        """
        
        # Extract basic info
        state = church_data.get('state', 'Unknown State')
        state_code = church_data.get('state_code', 'unknown')
        discovery_date = church_data.get('discovery_date', 'Unknown')
        churches = church_data.get('churches', [])
        
        if not churches:
            print("❌ No churches found in data")
            return None
        
        print(f"🗺️  Creating map for {state} with {len(churches)} churches")
        
        # Get state configuration
        state_config = self.get_state_config(state_code)
        
        # Create base map
        m = folium.Map(
            location=state_config['center'],
            zoom_start=state_config['zoom'],
            tiles='OpenStreetMap'
        )
        
        # Add tile layers
        folium.TileLayer('cartodbpositron', name='Light Map').add_to(m)
        folium.TileLayer('cartodbdark_matter', name='Dark Map').add_to(m)
        folium.TileLayer('Stamen Terrain', name='Terrain', 
                        attr='Map tiles by Stamen Design, CC BY 3.0 — Map data © OpenStreetMap contributors').add_to(m)
        
        # Create feature groups for regions
        regions = {}
        for region_name, color in state_config['regions'].items():
            regions[region_name] = folium.FeatureGroup(name=region_name)
        
        # Track statistics
        stats = {
            'total_churches': len(churches),
            'by_region': {},
            'by_county': {},
            'by_rating': {'high': 0, 'medium': 0, 'low': 0, 'unknown': 0}
        }
        
        # Add churches to map
        for church in churches:
            name = church.get('name', 'Unknown Church')
            address = church.get('address', 'No address')
            website = church.get('website', '')
            phone = church.get('phone', '')
            rating = church.get('rating', 'N/A')
            county = church.get('location', 'Unknown')
            region = church.get('region', 'Unknown')
            lat = church.get('latitude')
            lng = church.get('longitude')
            
            # Skip if no coordinates
            if not lat or not lng:
                continue
            
            # Update statistics
            if region not in stats['by_region']:
                stats['by_region'][region] = 0
            stats['by_region'][region] += 1
            
            if county not in stats['by_county']:
                stats['by_county'][county] = 0
            stats['by_county'][county] += 1
            
            # Categorize rating
            try:
                rating_num = float(rating)
                if rating_num >= 4.5:
                    stats['by_rating']['high'] += 1
                elif rating_num >= 3.5:
                    stats['by_rating']['medium'] += 1
                else:
                    stats['by_rating']['low'] += 1
            except:
                stats['by_rating']['unknown'] += 1
            
            # Create popup content
            popup_content = self._create_popup_content(church)
            
            # Choose color based on region
            color = state_config['regions'].get(region, 'gray')
            
            # Create marker
            marker = folium.Marker(
                location=[lat, lng],
                popup=folium.Popup(popup_content, max_width=350),
                tooltip=name,
                icon=folium.Icon(color=color, icon='church', prefix='fa')
            )
            
            # Add to appropriate region group
            if region in regions:
                marker.add_to(regions[region])
            else:
                # Add to main map if region not categorized
                marker.add_to(m)
        
        # Add region layers to map
        for region_name, region_group in regions.items():
            region_group.add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Add fullscreen plugin
        plugins.Fullscreen().add_to(m)
        
        # Add minimap
        minimap = plugins.MiniMap(tile_layer='cartodbpositron', position='bottomright')
        m.add_child(minimap)
        
        # Add statistics panel
        self._add_statistics_panel(m, stats, state, discovery_date)
        
        # Generate output filename if not provided
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            state_safe = state.lower().replace(' ', '_')
            output_file = f"{state_safe}_catholic_churches_map_{timestamp}.html"
        
        # Save map
        m.save(output_file)
        print(f"✅ Map saved to: {output_file}")
        
        # Print summary statistics
        self._print_summary_stats(stats, state)
        
        return output_file
    
    def _create_popup_content(self, church):
        """Create HTML popup content for a church"""
        name = church.get('name', 'Unknown Church')
        address = church.get('address', 'No address')
        website = church.get('website', '')
        phone = church.get('phone', '')
        rating = church.get('rating', 'N/A')
        county = church.get('location', 'Unknown')
        region = church.get('region', 'Unknown')
        
        popup_content = f"""
        <div style="width: 300px;">
            <h4 style="margin: 0 0 10px 0; color: #2c3e50;">{name}</h4>
            <p style="margin: 5px 0;"><strong>Address:</strong> {address}</p>
            <p style="margin: 5px 0;"><strong>County:</strong> {county}</p>
            <p style="margin: 5px 0;"><strong>Region:</strong> {region}</p>
            <p style="margin: 5px 0;"><strong>Rating:</strong> {rating}</p>
        """
        
        if phone:
            popup_content += f'<p style="margin: 5px 0;"><strong>Phone:</strong> {phone}</p>'
        
        if website:
            popup_content += f'<p style="margin: 5px 0;"><strong>Website:</strong> <a href="{website}" target="_blank">Visit</a></p>'
        
        popup_content += "</div>"
        return popup_content
    
    def _add_statistics_panel(self, map_obj, stats, state, discovery_date):
        """Add statistics panel to the map"""
        stats_html = f"""
        <div style="position: fixed; top: 10px; left: 10px; width: 320px; height: auto; 
                    background-color: white; border:2px solid grey; z-index:9999; font-size:14px; padding: 10px; max-height: 80vh; overflow-y: auto;">
            <h4 style="margin: 0 0 10px 0;">{state} Catholic Churches</h4>
            <p style="margin: 5px 0;"><strong>Total Churches:</strong> {stats['total_churches']}</p>
            <p style="margin: 5px 0;"><strong>Discovery Date:</strong> {discovery_date}</p>
            <hr style="margin: 10px 0;">
            <h5 style="margin: 10px 0 5px 0;">By Region:</h5>
        """
        
        for region, count in sorted(stats['by_region'].items(), key=lambda x: x[1], reverse=True):
            stats_html += f'<p style="margin: 2px 0;">{region}: {count}</p>'
        
        stats_html += """
            <hr style="margin: 10px 0;">
            <h5 style="margin: 10px 0 5px 0;">Top Counties:</h5>
        """
        
        # Show top 10 counties
        top_counties = sorted(stats['by_county'].items(), key=lambda x: x[1], reverse=True)[:10]
        for county, count in top_counties:
            stats_html += f'<p style="margin: 2px 0;">{county}: {count}</p>'
        
        stats_html += """
            <hr style="margin: 10px 0;">
            <h5 style="margin: 10px 0 5px 0;">Rating Distribution:</h5>
        """
        
        for rating_cat, count in stats['by_rating'].items():
            if count > 0:
                stats_html += f'<p style="margin: 2px 0;">{rating_cat.title()}: {count}</p>'
        
        stats_html += "</div>"
        
        # Add statistics div to map
        map_obj.get_root().html.add_child(folium.Element(stats_html))
    
    def _print_summary_stats(self, stats, state):
        """Print summary statistics to console"""
        print(f"\n📊 {state.upper()} SUMMARY STATISTICS:")
        print(f"Total Churches: {stats['total_churches']}")
        print(f"Regions Covered: {len(stats['by_region'])}")
        print(f"Counties Covered: {len(stats['by_county'])}")
        
        print(f"\n🏛️  TOP 10 COUNTIES BY CHURCH COUNT:")
        top_counties = sorted(stats['by_county'].items(), key=lambda x: x[1], reverse=True)[:10]
        for county, count in top_counties:
            print(f"  {county}: {count} churches")
        
        print(f"\n🗺️  REGIONAL BREAKDOWN:")
        for region, count in sorted(stats['by_region'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {region}: {count} churches")
        
        print(f"\n⭐ RATING DISTRIBUTION:")
        for rating_cat, count in stats['by_rating'].items():
            if count > 0:
                print(f"  {rating_cat.title()}: {count} churches")
    
    def map_from_file(self, file_path, output_file=None, custom_title=None):
        """
        Create a map directly from a JSON file
        
        Args:
            file_path (str): Path to the church data JSON file
            output_file (str): Output HTML file path
            custom_title (str): Custom title for the map
            
        Returns:
            str: Path to the generated map file
        """
        print(f"📂 Loading church data from: {file_path}")
        
        church_data = self.load_church_data(file_path)
        if not church_data:
            return None
        
        return self.create_church_map(church_data, output_file, custom_title)

def main():
    """Main function for command line usage"""
    if len(sys.argv) < 2:
        print("Usage: python universal_church_mapper.py <church_data_file.json> [output_file.html]")
        print("\nExample:")
        print("  python universal_church_mapper.py virginia_churches_discovered_20250802_103931.json")
        print("  python universal_church_mapper.py virginia_churches.json virginia_map.html")
        return
    
    file_path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    mapper = UniversalChurchMapper()
    result = mapper.map_from_file(file_path, output_file)
    
    if result:
        print(f"\n🎉 Map generation complete!")
        print(f"Open {result} in your web browser to view the interactive map.")

if __name__ == "__main__":
    main() 