# FinalRepeatableParishFinder

**Complete Nationwide Catholic Parish Discovery System**

This directory contains the final, repeatable system for discovering and mapping Catholic parishes across all 50 US states. It includes all necessary scripts, consolidated data from previous runs, and comprehensive documentation.

## 🎯 What's Included

### 📁 Directory Structure
```
FinalRepeatableParishFinder/
├── scripts/                        # All discovery and processing scripts
│   ├── run_complete_national_discovery.py    # Main orchestrator
│   ├── discover_counties.py                  # County discovery
│   ├── national_catholic_discovery.py        # Parish discovery with workers
│   ├── consolidate_data.py                   # Data consolidation
│   ├── create_national_map.py               # National map generation
│   ├── create_clustered_map.py              # Clustered map generation
│   ├── create_web_map.py                    # Web map generation
│   ├── enhanced_discovery.py                # Core discovery engine
│   ├── comprehensive_state_discoverer.py    # State-specific discovery
│   ├── universal_church_mapper.py           # Map generation utilities
│   ├── state_config.py                      # State configuration management
│   ├── claude_classifier.py                 # AI-powered classification
│   ├── discovery.py                         # Base discovery functionality
│   ├── generalized_discovery.py             # Generalized discovery logic
│   ├── create_virginia_map.py               # Virginia-specific mapping
│   ├── quick_map_example.py                 # Quick map examples
│   ├── test_universal_mapper.py             # Mapping tests
│   ├── discover_churches.py                 # Church discovery utilities
│   ├── rediscover_newyork.py                # New York rediscovery
│   └── rediscover_texas.py                  # Texas rediscovery
├── consolidated_data/              # Pre-discovered parish data (50 states)
│   ├── summary.json                        # Complete nationwide summary
│   ├── alabama_churches.json               # Alabama parishes
│   ├── alaska_churches.json                # Alaska parishes
│   ├── arizona_churches.json               # Arizona parishes
│   ├── arkansas_churches.json              # Arkansas parishes
│   ├── california_churches.json            # California parishes
│   ├── colorado_churches.json              # Colorado parishes
│   ├── connecticut_churches.json           # Connecticut parishes
│   ├── delaware_churches.json              # Delaware parishes
│   ├── florida_churches.json               # Florida parishes
│   ├── georgia_churches.json               # Georgia parishes
│   ├── hawaii_churches.json                # Hawaii parishes
│   ├── idaho_churches.json                 # Idaho parishes
│   ├── illinois_churches.json              # Illinois parishes
│   ├── indiana_churches.json               # Indiana parishes
│   ├── iowa_churches.json                  # Iowa parishes
│   ├── kansas_churches.json                # Kansas parishes
│   ├── kentucky_churches.json              # Kentucky parishes
│   ├── louisiana_churches.json             # Louisiana parishes
│   ├── maine_churches.json                 # Maine parishes
│   ├── maryland_churches.json              # Maryland parishes
│   ├── massachusetts_churches.json         # Massachusetts parishes
│   ├── michigan_churches.json              # Michigan parishes
│   ├── minnesota_churches.json             # Minnesota parishes
│   ├── mississippi_churches.json           # Mississippi parishes
│   ├── missouri_churches.json              # Missouri parishes
│   ├── montana_churches.json               # Montana parishes
│   ├── nebraska_churches.json              # Nebraska parishes
│   ├── nevada_churches.json                # Nevada parishes
│   ├── new_hampshire_churches.json         # New Hampshire parishes
│   ├── new_jersey_churches.json            # New Jersey parishes
│   ├── new_mexico_churches.json            # New Mexico parishes
│   ├── new_york_churches.json              # New York parishes
│   ├── north_carolina_churches.json        # North Carolina parishes
│   ├── north_dakota_churches.json          # North Dakota parishes
│   ├── ohio_churches.json                  # Ohio parishes
│   ├── oklahoma_churches.json              # Oklahoma parishes
│   ├── oregon_churches.json                # Oregon parishes
│   ├── pennsylvania_churches.json          # Pennsylvania parishes
│   ├── rhode_island_churches.json          # Rhode Island parishes
│   ├── south_carolina_churches.json        # South Carolina parishes
│   ├── south_dakota_churches.json          # South Dakota parishes
│   ├── tennessee_churches.json             # Tennessee parishes
│   ├── texas_churches.json                 # Texas parishes
│   ├── utah_churches.json                  # Utah parishes
│   ├── vermont_churches.json               # Vermont parishes
│   ├── virginia_churches.json              # Virginia parishes
│   ├── washington_churches.json            # Washington parishes
│   ├── west_virginia_churches.json         # West Virginia parishes
│   ├── wisconsin_churches.json             # Wisconsin parishes
│   └── wyoming_churches.json               # Wyoming parishes
├── requirements.txt                 # Python dependencies
├── env_example.txt                  # Environment variables template
└── README.md                        # This file
```

## 🚀 Quick Start

### Option 1: Use Existing Data (Recommended)
The `consolidated_data/` folder contains pre-discovered parish data for all 50 states. You can immediately:

1. **View the data**: Check `consolidated_data/summary.json` for nationwide statistics
2. **Generate maps**: Use the mapping scripts to create visualizations
3. **Process data**: Use consolidation scripts for analysis

### Option 2: Run Complete Discovery
To re-discover all parishes nationwide:

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp env_example.txt .env
# Edit .env with your API keys

# Run complete nationwide discovery with 5 workers
python3 scripts/run_complete_national_discovery.py --workers 5
```

## 📊 Current Data Summary

The `consolidated_data/` folder contains:

- **50 state files** with discovered Catholic parishes
- **Complete nationwide dataset** of Catholic parishes
- **Summary statistics** in `summary.json`
- **Ready-to-use data** for mapping and analysis

### Data Format
Each state file contains:
```json
{
  "state": "State Name",
  "parishes": [
    {
      "name": "Parish Name",
      "address": "Full Address",
      "latitude": 0.0,
      "longitude": 0.0,
      "phone": "Phone Number",
      "website": "Website URL",
      "diocese": "Diocese Name"
    }
  ],
  "total_parishes": 1234,
  "discovery_date": "2025-01-XX"
}
```

## 🔧 Core Scripts

### Main Orchestrator
- **`run_complete_national_discovery.py`** - Complete nationwide discovery with 5 workers

### Discovery Scripts
- **`discover_counties.py`** - Find all counties for each state
- **`national_catholic_discovery.py`** - Discover parishes with parallel workers
- **`enhanced_discovery.py`** - Core discovery engine with AI classification

### Data Processing
- **`consolidate_data.py`** - Consolidate individual state files
- **`comprehensive_state_discoverer.py`** - State-specific discovery logic

### Map Generation
- **`create_national_map.py`** - Create nationwide interactive map
- **`create_clustered_map.py`** - Create clustered map for dense areas
- **`create_web_map.py`** - Create web-optimized maps
- **`universal_church_mapper.py`** - Core mapping utilities

### AI and Classification
- **`claude_classifier.py`** - AI-powered parish classification
- **`generalized_discovery.py`** - Generalized discovery algorithms

## ⚡ Performance Features

### 5-Worker Parallel Processing
- **5x faster** parish discovery
- **Efficient API usage** with rate limiting
- **Automatic error recovery** for failed requests
- **Progress tracking** across all workers

### Batch Processing Strategy
- **County discovery**: Sequential (API rate limited)
- **Parish discovery**: Parallel with 5 workers
- **Map generation**: Parallel after discovery
- **Data consolidation**: Sequential for data integrity

## 📈 Expected Results

### Per State:
- **Counties**: 50-150 counties per state
- **Parishes**: 200-1,500 Catholic parishes per state
- **Data**: JSON file with parish details (name, address, coordinates, etc.)
- **Map**: Interactive HTML map with parish markers

### National Total:
- **States**: 50
- **Counties**: ~3,000 total
- **Parishes**: ~15,000-25,000 Catholic parishes nationwide
- **Maps**: 50 interactive state maps + 1 national summary

## 🔄 Common Use Cases

### 1. Generate Maps from Existing Data
```bash
# Create nationwide map
python3 scripts/create_national_map.py

# Create clustered map for dense areas
python3 scripts/create_clustered_map.py

# Create web-optimized map
python3 scripts/create_web_map.py
```

### 2. Analyze Parish Distribution
```bash
# Consolidate data for analysis
python3 scripts/consolidate_data.py

# Check summary statistics
cat consolidated_data/summary.json
```

### 3. Rediscover Specific States
```bash
# Rediscover New York
python3 scripts/rediscover_newyork.py

# Rediscover Texas
python3 scripts/rediscover_texas.py
```

### 4. Individual State Discovery
```bash
# Discover parishes for specific state
python3 scripts/enhanced_discovery.py --state CA --workers 5
```

## 🚨 Important Notes

### API Requirements
- **Google Places API key** (required for discovery)
- **Claude API key** (optional, for AI classification)
- **Estimated cost**: $50-100 for all 50 states

### Data Quality
- **Catholic filtering**: Parishes are filtered for Catholic denomination
- **Address validation**: Ensures parishes are in correct state
- **Duplicate removal**: Automatic removal of duplicate parishes
- **AI classification**: Uses Claude AI for parish classification

### Error Recovery
- **Failed states**: Logged and can be retried individually
- **Progress saving**: Progress saved after each state
- **Resume capability**: Can resume from last successful state

## 📈 Monitoring Progress

### Real-time Monitoring
- **Console output**: Shows real-time progress across all workers
- **Progress files**: Individual state progress in output/data/
- **Summary file**: Overall progress in output/national_discovery_summary.json

### Progress Indicators
- **County discovery**: Shows counties found per state
- **Parish discovery**: Shows parishes found per worker
- **Map generation**: Shows maps created per state
- **Data consolidation**: Shows consolidated files created

## 🎉 Final Output

After running the complete discovery, you'll have:

### Data Files
- **50 state data files** with parish details
- **50 consolidated files** for easy access
- **1 national summary** with statistics
- **Complete database** of Catholic parishes nationwide

### Interactive Maps
- **50 state maps** with parish markers
- **1 national map** with all parishes
- **1 clustered map** for dense areas
- **Web-optimized maps** for online sharing

### Statistics
- **Total parishes discovered**
- **Parishes per state**
- **Geographic distribution**
- **Discovery success rates**

## 🔧 Configuration

### Environment Variables
Copy `env_example.txt` to `.env` and configure:
- **Google Places API key**
- **Claude API key** (for AI classification)
- **Rate limiting settings**
- **Output directory paths**

### Customization
- **Worker count**: Adjust `--workers` parameter
- **State selection**: Modify state lists in scripts
- **Search radius**: Adjust search parameters
- **Map styling**: Customize map appearance

## 🚀 Getting Started

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Configure environment**: Copy `env_example.txt` to `.env`
3. **Set API keys**: Add your Google Places and Claude API keys
4. **Choose option**:
   - **Use existing data**: Check `consolidated_data/` folder
   - **Run discovery**: `python3 scripts/run_complete_national_discovery.py --workers 5`
5. **Monitor progress**: Watch console output and progress files
6. **Review results**: Check output directory for results

The system is designed to run unattended and will automatically handle all aspects of nationwide Catholic parish discovery with optimal performance using 5 parallel workers. 