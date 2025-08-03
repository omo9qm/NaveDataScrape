#!/usr/bin/env python3
"""
Single Church Schedule Extraction Test
Using Claude with improved instructions
"""

import requests
from bs4 import BeautifulSoup
from claude_schedule_extractor import ClaudeScheduleExtractor
import json

def scrape_church_website(url):
    """Scrape a church website with Selenium fallback"""
    try:
        # First try with requests
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        print(f"Requests failed: {e}")
        print("Trying with Selenium...")
        
        try:
            # Fallback to Selenium
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service
            
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            # Try to use Homebrew chromedriver
            try:
                service = Service('/opt/homebrew/bin/chromedriver')
                driver = webdriver.Chrome(service=service, options=chrome_options)
            except:
                # Fallback to webdriver-manager
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=chrome_options)
            
            driver.get(url)
            driver.implicitly_wait(5)
            
            # Get page source
            page_source = driver.page_source
            driver.quit()
            
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
            
        except Exception as e2:
            print(f"Selenium also failed: {e2}")
            return None

def test_church_extraction():
    """Test extraction on a specific church"""
    
    # Test church - St. Thomas Aquinas in Charlottesville
    church_name = "St. Thomas Aquinas Catholic Church"
    church_url = "https://stauva.org/"
    
    print(f"🏛️ Testing Schedule Extraction")
    print(f"Church: {church_name}")
    print(f"Website: {church_url}")
    print("=" * 60)
    
    # Scrape the website
    print("📥 Scraping website...")
    website_content = scrape_church_website(church_url)
    
    if not website_content:
        print("❌ Failed to scrape website")
        return
    
    print(f"✅ Website scraped ({len(website_content)} characters)")
    print(f"📄 First 500 characters:")
    print(website_content[:500])
    print("..." if len(website_content) > 500 else "")
    print()
    
    # Extract schedule using Claude
    print("🤖 Extracting schedule with Claude...")
    extractor = ClaudeScheduleExtractor()
    
    try:
        schedule_data = extractor.extract_schedule_comprehensive(church_name, website_content)
        
        print("📊 Extraction Results:")
        print(json.dumps(schedule_data, indent=2))
        
        # Check if we got actual schedule data
        mass_schedule = schedule_data.get('mass_schedule', {})
        confession_schedule = schedule_data.get('confession_schedule', {})
        adoration_schedule = schedule_data.get('adoration_schedule', {})
        
        print("\n📋 Schedule Summary:")
        print(f"Mass Schedule: {mass_schedule}")
        print(f"Confession Schedule: {confession_schedule}")
        print(f"Adoration Schedule: {adoration_schedule}")
        print(f"Confidence Score: {schedule_data.get('confidence_score', 0):.2f}")
        
        # Check if we have any actual times
        has_mass_times = any(mass_schedule.get(day, []) for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'])
        has_confession_times = confession_schedule.get('regular_times', []) or confession_schedule.get('by_appointment', False)
        has_adoration_times = adoration_schedule.get('regular_times', []) or adoration_schedule.get('perpetual', False)
        
        print(f"\n✅ Has Mass Times: {has_mass_times}")
        print(f"✅ Has Confession Times: {has_confession_times}")
        print(f"✅ Has Adoration Times: {has_adoration_times}")
        
        if has_mass_times or has_confession_times or has_adoration_times:
            print("\n🎉 SUCCESS: Schedule data extracted!")
        else:
            print("\n❌ FAILURE: No schedule data found")
            
    except Exception as e:
        print(f"❌ Error during extraction: {e}")

if __name__ == "__main__":
    test_church_extraction() 