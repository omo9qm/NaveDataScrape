#!/usr/bin/env python3
"""
Comprehensive Church Schedule Extraction Test
Scrapes main page + navigates to additional pages for complete schedule data
"""

import requests
from bs4 import BeautifulSoup
from claude_schedule_extractor import ClaudeScheduleExtractor
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def scrape_with_selenium_and_navigation(url):
    """Scrape website with Selenium and navigate to additional pages"""
    
    try:
        # Setup Selenium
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
        
        print("🌐 Loading main page...")
        driver.get(url)
        time.sleep(3)
        
        # Get main page content
        main_content = driver.page_source
        soup = BeautifulSoup(main_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        main_text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in main_text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        main_text = ' '.join(chunk for chunk in chunks if chunk)
        
        print(f"✅ Main page scraped ({len(main_text)} characters)")
        
        # Look for navigation links to schedule-related pages
        additional_content = ""
        
        # Common schedule-related page names
        schedule_keywords = [
            "mass", "confession", "schedule", "times", "liturgy", "worship", 
            "sacraments", "services", "adoration", "reconciliation"
        ]
        
        # Find all links
        links = soup.find_all('a', href=True)
        schedule_links = []
        
        for link in links:
            link_text = link.get_text().lower()
            href = link.get('href', '').lower()
            
            # Check if link is related to schedules
            for keyword in schedule_keywords:
                if keyword in link_text or keyword in href:
                    if href.startswith('http'):
                        schedule_links.append(href)
                    elif href.startswith('/'):
                        # Relative URL
                        base_url = url.rstrip('/')
                        schedule_links.append(base_url + href)
                    break
        
        print(f"🔍 Found {len(schedule_links)} potential schedule-related links")
        
        # Visit each schedule-related page
        for i, link_url in enumerate(schedule_links[:3]):  # Limit to first 3 pages
            try:
                print(f"📄 Visiting page {i+1}: {link_url}")
                driver.get(link_url)
                time.sleep(2)
                
                page_source = driver.page_source
                page_soup = BeautifulSoup(page_source, 'html.parser')
                
                # Remove script and style elements
                for script in page_soup(["script", "style"]):
                    script.decompose()
                
                page_text = page_soup.get_text()
                
                # Clean up whitespace
                lines = (line.strip() for line in page_text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                page_text = ' '.join(chunk for chunk in chunks if chunk)
                
                additional_content += f"\n\n--- PAGE {i+1}: {link_url} ---\n"
                additional_content += page_text[:2000]  # Limit each page to 2000 chars
                
                print(f"✅ Page {i+1} scraped ({len(page_text)} characters)")
                
            except Exception as e:
                print(f"❌ Error scraping page {i+1}: {e}")
                continue
        
        driver.quit()
        
        return main_text, additional_content
        
    except Exception as e:
        print(f"❌ Selenium error: {e}")
        return None, None

def test_comprehensive_extraction():
    """Test comprehensive extraction on St. Thomas Aquinas"""
    
    church_name = "St. Thomas Aquinas Catholic Church"
    church_url = "https://stauva.org/"
    
    print(f"🏛️ Comprehensive Schedule Extraction Test")
    print(f"Church: {church_name}")
    print(f"Website: {church_url}")
    print("=" * 60)
    
    # Scrape with navigation
    main_content, additional_content = scrape_with_selenium_and_navigation(church_url)
    
    if not main_content:
        print("❌ Failed to scrape website")
        return
    
    print(f"\n📊 Content Summary:")
    print(f"Main page: {len(main_content)} characters")
    print(f"Additional pages: {len(additional_content)} characters")
    
    # Show what we found
    print(f"\n🔍 Searching for schedule keywords in additional content...")
    keywords = ["confession", "reconciliation", "adoration", "mass", "schedule"]
    for keyword in keywords:
        if keyword.lower() in additional_content.lower():
            print(f"✅ Found '{keyword}' in additional content")
            # Show context
            index = additional_content.lower().find(keyword.lower())
            start = max(0, index - 100)
            end = min(len(additional_content), index + 200)
            context = additional_content[start:end]
            print(f"Context: {context}")
            print("-" * 40)
    
    # Extract schedule using Claude with additional content
    print(f"\n🤖 Extracting schedule with Claude (comprehensive)...")
    extractor = ClaudeScheduleExtractor()
    
    try:
        schedule_data = extractor.extract_schedule_comprehensive(church_name, main_content, additional_content)
        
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
    test_comprehensive_extraction() 