# ScheduleExtractionSystem

**Advanced Catholic Parish Schedule Extraction System**

This system provides multiple approaches to extract Mass, Confession, and Adoration schedules from Catholic parish websites using AI-powered extraction, Selenium automation, and smart navigation techniques.

## 🎯 Overview

The ScheduleExtractionSystem offers three main extraction strategies:

1. **AI-Powered Extraction** - Uses Claude AI for superior understanding and extraction
2. **Selenium Automation** - Bypasses Cloudflare and dynamic content
3. **Smart Navigation** - Intelligently navigates complex website structures

## 📁 File Structure

```
ScheduleExtractionSystem/
├── claude_schedule_extractor.py           # Claude AI-powered extraction
├── improved_schedule_extractor.py         # Multi-stage extraction with ChatGPT
├── smart_navigation_extractor.py          # Smart website navigation
├── virginia_selenium_scraper.py           # Selenium-based scraper
├── virginia_efficient_scraper.py          # Virginia-specific efficient scraper
├── efficient_tiered_scraper.py            # Tiered extraction approach
├── 2_schedule_extraction.py               # Tiered extraction system
├── test_claude_integration.py             # Claude integration testing
├── test_selenium_scraper.py               # Selenium testing
├── test_cloudflare_selenium_fallback.py   # Cloudflare bypass testing
├── test_chatgpt_extraction.py             # ChatGPT extraction testing
├── test_single_church_extraction.py       # Single church extraction testing
├── test_comprehensive_extraction.py       # Comprehensive extraction testing
├── requirements.txt                       # Python dependencies
├── env_example.txt                        # Environment variables template
└── README.md                              # This file
```

## 🚀 Quick Start

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp env_example.txt .env
# Edit .env with your API keys:
# - OPENAI_API_KEY (for ChatGPT)
# - ANTHROPIC_API_KEY (for Claude)
```

### Basic Usage

#### 1. Claude AI Extraction (Recommended)
```python
from claude_schedule_extractor import ClaudeScheduleExtractor

extractor = ClaudeScheduleExtractor()
schedule = extractor.extract_schedule_comprehensive(
    church_name="St. Mary's Catholic Church",
    website_content="<website HTML content>"
)
```

#### 2. Improved Multi-Stage Extraction
```python
from improved_schedule_extractor import ImprovedScheduleExtractor

extractor = ImprovedScheduleExtractor()
schedule = extractor.extract_schedule_comprehensive(
    church_name="St. Mary's Catholic Church",
    website_content="<website HTML content>"
)
```

#### 3. Smart Navigation with Selenium
```python
from smart_navigation_extractor import SmartNavigationExtractor

extractor = SmartNavigationExtractor()
schedule = extractor.extract_schedule_comprehensive(
    church_name="St. Mary's Catholic Church",
    url="https://stmarys.example.com"
)
```

## 🔧 Core Components

### 1. Claude Schedule Extractor (`claude_schedule_extractor.py`)

**Features:**
- **Claude AI Integration** - Uses Anthropic's Claude for superior understanding
- **Catholic Knowledge** - Deep understanding of Catholic terminology
- **Comprehensive Extraction** - Mass, Confession, and Adoration schedules
- **Validation & Cleaning** - Automatic data validation and formatting

**Key Methods:**
- `extract_schedule_comprehensive()` - Main extraction method
- `_create_extraction_prompt()` - Creates detailed AI prompts
- `_validate_and_clean_schedule()` - Validates and cleans extracted data

**Usage:**
```python
extractor = ClaudeScheduleExtractor()
schedule = extractor.extract_schedule_comprehensive(
    church_name="St. Mary's",
    website_content=html_content
)
```

### 2. Improved Schedule Extractor (`improved_schedule_extractor.py`)

**Features:**
- **Multi-Stage Extraction** - Progressive refinement approach
- **ChatGPT Integration** - Uses OpenAI's GPT for extraction
- **Catholic Terminology** - Comprehensive Catholic vocabulary
- **Advanced Validation** - Multiple validation layers

**Extraction Stages:**
1. **Time Content Extraction** - Find all time-related content
2. **Service Classification** - Classify by Mass/Confession/Adoration
3. **Validation & Structure** - Validate and structure data
4. **ChatGPT Refinement** - Final AI-powered refinement

**Usage:**
```python
extractor = ImprovedScheduleExtractor()
schedule = extractor.extract_schedule_comprehensive(
    church_name="St. Mary's",
    website_content=html_content
)
```

### 3. Smart Navigation Extractor (`smart_navigation_extractor.py`)

**Features:**
- **Cloudflare Bypass** - Advanced anti-detection measures
- **Smart Navigation** - Intelligent website structure analysis
- **Selenium Integration** - Full browser automation
- **Fallback Strategies** - Multiple bypass strategies

**Navigation Capabilities:**
- **Structure Analysis** - Analyzes website navigation structure
- **Priority Pages** - Focuses on schedule-related pages
- **Cloudflare Detection** - Detects and bypasses Cloudflare protection
- **Multiple Strategies** - Different approaches for different scenarios

**Usage:**
```python
extractor = SmartNavigationExtractor()
schedule = extractor.extract_schedule_comprehensive(
    church_name="St. Mary's",
    url="https://stmarys.example.com"
)
```

### 4. Virginia Selenium Scraper (`virginia_selenium_scraper.py`)

**Features:**
- **Selenium Automation** - Full browser control
- **Virginia-Specific** - Optimized for Virginia parishes
- **Comprehensive Extraction** - Mass, Confession, Adoration
- **Error Handling** - Robust error recovery

**Capabilities:**
- **Dynamic Content** - Handles JavaScript-rendered content
- **Anti-Detection** - Bypasses bot detection
- **Multiple Attempts** - Retry logic for failed extractions
- **Data Validation** - Ensures data quality

### 5. Virginia Efficient Scraper (`virginia_efficient_scraper.py`)

**Features:**
- **Efficient Processing** - Optimized for speed and accuracy
- **Virginia-Specific** - Tailored for Virginia parish patterns
- **Multi-Method Extraction** - Combines Claude AI and improved extraction
- **Batch Processing** - Handles multiple churches efficiently

**Capabilities:**
- **Hybrid Approach** - Uses both Claude AI and ChatGPT
- **Fallback Logic** - Multiple extraction strategies
- **Performance Optimization** - Fast processing with high accuracy
- **Comprehensive Coverage** - Mass, Confession, and Adoration schedules

### 6. Efficient Tiered Scraper (`efficient_tiered_scraper.py`)

**Features:**
- **Tiered Approach** - Progressive extraction strategies
- **Efficiency Focus** - Optimized for speed and resource usage
- **Claude AI Integration** - Primary extraction method
- **Error Recovery** - Automatic fallback mechanisms

**Capabilities:**
- **Progressive Refinement** - Multiple extraction attempts
- **Resource Management** - Efficient API usage
- **Quality Assurance** - Validation at each tier
- **Scalable Processing** - Handles large datasets efficiently

## 📊 Schedule Data Format

All extractors return data in this standardized format:

```json
{
  "church_name": "St. Mary's Catholic Church",
  "extraction_method": "claude_ai",
  "extraction_confidence": 0.95,
  "mass_schedule": {
    "sunday": ["8:00 AM", "10:30 AM", "5:00 PM"],
    "monday": ["8:00 AM"],
    "tuesday": ["8:00 AM"],
    "wednesday": ["8:00 AM"],
    "thursday": ["8:00 AM"],
    "friday": ["8:00 AM"],
    "saturday": ["5:00 PM"],
    "holy_days": ["9:00 AM"]
  },
  "confession_schedule": {
    "saturday": ["3:00 PM - 4:00 PM"],
    "by_appointment": true
  },
  "adoration_schedule": {
    "first_friday": ["7:00 PM - 8:00 PM"],
    "perpetual": false
  },
  "extraction_notes": "Schedule information clearly presented on website",
  "extraction_timestamp": "2025-01-XX"
}
```

## ⚡ Performance Comparison

| Method | Speed | Accuracy | Cloudflare Bypass | Complexity |
|--------|-------|----------|-------------------|------------|
| Claude AI | Fast | High | No | Low |
| Improved | Medium | High | No | Medium |
| Smart Navigation | Slow | High | Yes | High |
| Selenium | Slow | High | Yes | High |

## 🔄 Extraction Strategies

### Strategy 1: Claude AI (Recommended for most cases)
```python
# Best for: Clear, well-structured websites
extractor = ClaudeScheduleExtractor()
schedule = extractor.extract_schedule_comprehensive(church_name, content)
```

### Strategy 2: Improved Multi-Stage
```python
# Best for: Complex websites with mixed content
extractor = ImprovedScheduleExtractor()
schedule = extractor.extract_schedule_comprehensive(church_name, content)
```

### Strategy 3: Smart Navigation
```python
# Best for: Cloudflare-protected or complex navigation
extractor = SmartNavigationExtractor()
schedule = extractor.extract_schedule_comprehensive(church_name, url)
```

### Strategy 4: Selenium Fallback
```python
# Best for: JavaScript-heavy or anti-bot websites
scraper = VirginiaSeleniumScraper()
schedule = scraper.extract_schedule_from_url(url)
```

## 🧪 Testing

### Core Testing
```bash
# Test Claude AI integration
python3 test_claude_integration.py

# Test Selenium scraper
python3 test_selenium_scraper.py

# Test Cloudflare bypass
python3 test_cloudflare_selenium_fallback.py
```

### Advanced Testing
```bash
# Test ChatGPT extraction
python3 test_chatgpt_extraction.py

# Test single church extraction
python3 test_single_church_extraction.py

# Test comprehensive extraction
python3 test_comprehensive_extraction.py
```

### Testing Files Overview
- **`test_claude_integration.py`** - Verify Claude AI API functionality
- **`test_selenium_scraper.py`** - Test browser automation capabilities
- **`test_cloudflare_selenium_fallback.py`** - Test anti-detection measures
- **`test_chatgpt_extraction.py`** - Test ChatGPT-based extraction
- **`test_single_church_extraction.py`** - Test extraction on individual churches
- **`test_comprehensive_extraction.py`** - Test full extraction pipeline

## 🚨 Important Notes

### API Requirements
- **Claude API Key** (Anthropic) - Required for Claude extraction
- **OpenAI API Key** - Required for ChatGPT extraction
- **Estimated cost**: $5-20 per 1000 extractions

### Rate Limiting
- **Claude**: 5 requests per minute
- **ChatGPT**: 60 requests per minute
- **Built-in delays**: Automatic rate limiting in all extractors

### Error Handling
- **Automatic retries**: Failed extractions are retried
- **Fallback methods**: Multiple extraction strategies
- **Graceful degradation**: Returns partial data when possible

### Data Quality
- **Catholic filtering**: Focuses on Catholic terminology
- **Time validation**: Validates and standardizes time formats
- **Duplicate removal**: Removes duplicate schedule entries
- **Confidence scoring**: Provides confidence levels for extractions

## 📈 Best Practices

### 1. Choose the Right Method
- **Simple websites**: Use Claude AI
- **Complex websites**: Use Improved Multi-Stage
- **Protected websites**: Use Smart Navigation
- **JavaScript-heavy**: Use Selenium

### 2. Optimize for Speed
- **Batch processing**: Process multiple churches together
- **Caching**: Cache successful extractions
- **Parallel processing**: Use multiple workers

### 3. Ensure Quality
- **Validate results**: Check confidence scores
- **Manual review**: Review low-confidence extractions
- **Update regularly**: Refresh data periodically

## 🔧 Configuration

### Environment Variables
```bash
# Required for Claude AI
ANTHROPIC_API_KEY=your_claude_api_key

# Required for ChatGPT
OPENAI_API_KEY=your_openai_api_key

# Optional: Selenium settings
CHROME_DRIVER_PATH=/path/to/chromedriver
SELENIUM_HEADLESS=true
```

### Customization
- **Extraction prompts**: Modify AI prompts for specific needs
- **Time formats**: Customize time format recognition
- **Catholic terms**: Add church-specific terminology
- **Validation rules**: Adjust validation criteria

## 🚀 Getting Started

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Configure environment**: Copy `env_example.txt` to `.env`
3. **Set API keys**: Add your Claude and OpenAI API keys
4. **Choose method**: Select appropriate extraction method
5. **Test extraction**: Run test scripts to verify setup
6. **Start extracting**: Use the chosen extractor for your data

The system is designed to handle various website complexities and provides multiple fallback strategies to ensure successful schedule extraction from Catholic parish websites. 