# NaveDataScrape

**Complete Catholic Parish Discovery and Schedule Extraction System**

This repository contains two comprehensive systems for discovering Catholic parishes nationwide and extracting their Mass, Confession, and Adoration schedules.

## 🎯 Overview

This project provides two main systems:

1. **FinalRepeatableParishFinder** - Nationwide Catholic parish discovery with 5-worker parallel processing
2. **ScheduleExtractionSystem** - Advanced schedule extraction using AI, Selenium, and smart navigation

## 📁 Repository Structure

```
NaveDataScrape/
├── FinalRepeatableParishFinder/     # Complete parish discovery system
│   ├── scripts/                     # 20 Python scripts for discovery
│   ├── consolidated_data/           # Pre-discovered parish data (50 states)
│   ├── requirements.txt             # Dependencies
│   └── README.md                    # Detailed documentation
├── ScheduleExtractionSystem/        # Advanced schedule extraction
│   ├── claude_schedule_extractor.py # Claude AI-powered extraction
│   ├── improved_schedule_extractor.py # Multi-stage extraction
│   ├── smart_navigation_extractor.py # Smart website navigation
│   ├── virginia_selenium_scraper.py # Selenium-based scraper
│   ├── test_*.py                    # Comprehensive testing suite
│   ├── requirements.txt             # Dependencies
│   └── README.md                    # Detailed documentation
├── src/                             # Additional source files
├── test_data/                       # Test data and results
└── README.md                        # This file
```

## 🚀 Quick Start

### Parish Discovery
```bash
cd FinalRepeatableParishFinder
pip install -r requirements.txt
python3 scripts/run_complete_national_discovery.py --workers 5
```

### Schedule Extraction
```bash
cd ScheduleExtractionSystem
pip install -r requirements.txt
python3 claude_schedule_extractor.py
```

## 🔧 Key Features

### FinalRepeatableParishFinder
- **5-worker parallel processing** for maximum speed
- **Complete nationwide coverage** of all 50 US states
- **Pre-discovered data** for immediate use
- **Interactive map generation** for visualization
- **AI-powered classification** with Claude

### ScheduleExtractionSystem
- **Multiple extraction strategies** (Claude AI, ChatGPT, Selenium)
- **Cloudflare bypass** capabilities
- **Smart navigation** for complex websites
- **Comprehensive testing** suite
- **Standardized output** format

## 📊 Data Coverage

- **50 US states** with parish data
- **~15,000-25,000 Catholic parishes** nationwide
- **Mass, Confession, and Adoration schedules**
- **Interactive maps** for each state
- **Consolidated datasets** for easy access

## 🛠️ Technologies Used

- **Python 3.8+**
- **Claude AI** (Anthropic) for intelligent extraction
- **ChatGPT** (OpenAI) for multi-stage processing
- **Selenium** for browser automation
- **Google Places API** for parish discovery
- **BeautifulSoup** for web scraping
- **Folium** for interactive mapping

## 📈 Performance

- **5x faster** parish discovery with parallel workers
- **High accuracy** schedule extraction with AI
- **Automatic error recovery** and retry logic
- **Rate limiting** for API compliance
- **Progress tracking** across all operations

## 🔐 Security

- **Environment variables** for API keys
- **Gitignore** configured for sensitive files
- **No hardcoded credentials** in code
- **Secure API usage** with rate limiting

## 📚 Documentation

Each system has comprehensive documentation:

- **[FinalRepeatableParishFinder README](FinalRepeatableParishFinder/README.md)** - Complete parish discovery guide
- **[ScheduleExtractionSystem README](ScheduleExtractionSystem/README.md)** - Schedule extraction guide

## 🤝 Contributing

This project is designed for Catholic parish data collection and analysis. Contributions are welcome for:

- **Improved extraction accuracy**
- **Additional parish discovery methods**
- **Enhanced mapping capabilities**
- **Performance optimizations**

## 📄 License

This project is for educational and research purposes related to Catholic parish data collection.

## 🎉 Acknowledgments

- **Anthropic Claude** for intelligent schedule extraction
- **OpenAI ChatGPT** for multi-stage processing
- **Google Places API** for parish discovery
- **Catholic parishes** for making schedule information available online

---

**Note**: This system is designed to respect website terms of service and implement appropriate rate limiting for all API calls. 