#!/usr/bin/env python3
"""
Create Web-Based National Catholic Church Map
Uses Flask to serve churches dynamically based on zoom/pan
"""

import os
import json
import glob
from datetime import datetime
from flask import Flask, render_template, jsonify, request
import folium
from folium import plugins

app = Flask(__name__)

# Global variable to store all church data
ALL_CHURCHES = []
CHURCHES_BY_STATE = {}

def load_all_church_data():
    """Load all church data from files"""
    global ALL_CHURCHES, CHURCHES_BY_STATE
    
    print("🔍 Loading all church data...")
    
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
                ALL_CHURCHES.extend(churches)
                CHURCHES_BY_STATE[state_name] = churches
            else:
                print(f"⚠️ {state_name.title()}: No churches")
                
        except Exception as e:
            print(f"❌ Error loading {state_name}: {e}")
    
    print(f"📊 Total churches loaded: {len(ALL_CHURCHES)}")
    print(f"📊 States with churches: {len(CHURCHES_BY_STATE)}")

@app.route('/')
def index():
    """Main map page"""
    return render_template('map.html')

@app.route('/api/churches')
def get_churches():
    """API endpoint to get churches based on bounds"""
    bounds = request.args.get('bounds')
    state = request.args.get('state')
    
    if state and state in CHURCHES_BY_STATE:
        # Return churches for specific state
        churches = CHURCHES_BY_STATE[state]
    else:
        # Return all churches (for initial load)
        churches = ALL_CHURCHES
    
    # Limit to first 1000 for performance
    return jsonify(churches[:1000])

@app.route('/api/states')
def get_states():
    """API endpoint to get state statistics"""
    stats = {}
    for state, churches in CHURCHES_BY_STATE.items():
        stats[state] = len(churches)
    
    return jsonify(stats)

@app.route('/api/churches/<state>')
def get_churches_by_state(state):
    """API endpoint to get churches for a specific state"""
    if state in CHURCHES_BY_STATE:
        return jsonify(CHURCHES_BY_STATE[state])
    else:
        return jsonify([])

def create_templates():
    """Create the HTML template for the web map"""
    os.makedirs('templates', exist_ok=True)
    
    template_html = """
<!DOCTYPE html>
<html>
<head>
    <title>National Catholic Churches Map</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>
    <style>
        body { margin: 0; padding: 0; }
        #map { width: 100%; height: 100vh; }
        .info-panel {
            position: absolute;
            top: 10px;
            right: 10px;
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 0 10px rgba(0,0,0,0.3);
            z-index: 1000;
            max-width: 300px;
        }
        .state-list {
            max-height: 200px;
            overflow-y: auto;
        }
        .state-item {
            cursor: pointer;
            padding: 5px;
            border-bottom: 1px solid #eee;
        }
        .state-item:hover {
            background: #f0f0f0;
        }
        .loading {
            text-align: center;
            padding: 20px;
            color: #666;
        }
    </style>
</head>
<body>
    <div id="map"></div>
    <div class="info-panel">
        <h3>National Catholic Churches</h3>
        <div id="stats">Loading...</div>
        <h4>States:</h4>
        <div id="state-list" class="state-list">Loading...</div>
    </div>

    <script>
        // Initialize map
        var map = L.map('map').setView([39.8283, -98.5795], 4);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);

        var markers = [];
        var currentState = null;

        // Load state statistics
        fetch('/api/states')
            .then(response => response.json())
            .then(states => {
                let statsHtml = '';
                let stateListHtml = '';
                let totalChurches = 0;
                
                for (let state in states) {
                    totalChurches += states[state];
                    stateListHtml += `<div class="state-item" onclick="loadState('${state}')">${state.toUpperCase()}: ${states[state]} churches</div>`;
                }
                
                document.getElementById('stats').innerHTML = `Total: ${totalChurches} churches`;
                document.getElementById('state-list').innerHTML = stateListHtml;
            });

        function loadState(state) {
            // Clear existing markers
            markers.forEach(marker => map.removeLayer(marker));
            markers = [];
            
            currentState = state;
            
            fetch(`/api/churches/${state}`)
                .then(response => response.json())
                .then(churches => {
                    churches.forEach(church => {
                        if (church.latitude && church.longitude) {
                            var marker = L.marker([church.latitude, church.longitude])
                                .bindPopup(`
                                    <b>${church.name}</b><br>
                                    ${church.address}<br>
                                    State: ${church.state}
                                `);
                            marker.addTo(map);
                            markers.push(marker);
                        }
                    });
                    
                    // Fit map to markers
                    if (markers.length > 0) {
                        var group = new L.featureGroup(markers);
                        map.fitBounds(group.getBounds());
                    }
                });
        }

        // Load all churches initially (limited)
        fetch('/api/churches')
            .then(response => response.json())
            .then(churches => {
                churches.forEach(church => {
                    if (church.latitude && church.longitude) {
                        var marker = L.marker([church.latitude, church.longitude])
                            .bindPopup(`
                                <b>${church.name}</b><br>
                                ${church.address}<br>
                                State: ${church.state}
                            `);
                        marker.addTo(map);
                        markers.push(marker);
                    }
                });
            });
    </script>
</body>
</html>
    """
    
    with open('templates/map.html', 'w') as f:
        f.write(template_html)

def main():
    """Main function to start the web server"""
    print("🚀 Starting Web-Based National Catholic Church Map")
    print("=" * 50)
    
    # Load all church data
    load_all_church_data()
    
    if not ALL_CHURCHES:
        print("❌ No churches found")
        return
    
    # Create templates
    create_templates()
    
    print(f"\n🌐 Starting web server...")
    print(f"📊 Total churches: {len(ALL_CHURCHES):,}")
    print(f"🌍 States: {len(CHURCHES_BY_STATE)}")
    print(f"🔗 Open your browser to: http://localhost:5000")
    
    # Start Flask server
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == "__main__":
    main() 