#!/usr/bin/env python3
"""
Efficient Tiered Church Scraper
Implements a tiered approach: Requests → Claude → Selenium → Cloudflare Bypass
"""

import requests
from bs4 import BeautifulSoup
from claude_schedule_extractor import ClaudeScheduleExtractor
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import re

class EfficientTieredScraper:
    def __init__(self):
        self.extractor = ClaudeScheduleExtractor()
        self.selenium_driver = None
        
    def detect_cloudflare_block(self, page_source, title=""):
        """Detect if we're being blocked by Cloudflare"""
        cloudflare_indicators = [
            "cloudflare",
            "just a moment",
            "checking your browser",
            "ddos protection",
            "security check",
            "ray id:",
            "cf-ray"
        ]
        
        page_lower = page_source.lower()
        title_lower = title.lower()
        
        for indicator in cloudflare_indicators:
            if indicator in page_lower or indicator in title_lower:
                return True
        return False
    
    def tier_1_requests(self, url):
        """Tier 1: Fast requests attempt"""
        print("🔄 Tier 1: Trying requests...")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if self.detect_cloudflare_block(response.text, ""):
                print("❌ Cloudflare detected with requests")
                return None
            
            print("✅ Requests successful!")
            return response.text
            
        except Exception as e:
            print(f"❌ Requests failed: {e}")
            return None
    
    def tier_2_claude_extraction(self, church_name, content):
        """Tier 2: Extract schedule using Claude"""
        print("🔄 Tier 2: Extracting with Claude...")
        
        try:
            # Parse content
            soup = BeautifulSoup(content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Extract schedule
            schedule_data = self.extractor.extract_schedule_comprehensive(church_name, text)
            
            if schedule_data and schedule_data.get('confidence_score', 0) > 0.5:
                print("✅ Claude extraction successful!")
                return schedule_data
            else:
                print("❌ Claude extraction failed or low confidence")
                return None
                
        except Exception as e:
            print(f"❌ Claude extraction error: {e}")
            return None
    
    def tier_3_selenium(self, url):
        """Tier 3: Basic Selenium attempt"""
        print("🔄 Tier 3: Trying basic Selenium...")
        
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            try:
                service = Service('/opt/homebrew/bin/chromedriver')
                driver = webdriver.Chrome(service=service, options=chrome_options)
            except:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=chrome_options)
            
            driver.get(url)
            time.sleep(5)
            
            page_source = driver.page_source
            driver.quit()
            
            if self.detect_cloudflare_block(page_source, driver.title):
                print("❌ Cloudflare detected with basic Selenium")
                return None
            
            print("✅ Basic Selenium successful!")
            return page_source
            
        except Exception as e:
            print(f"❌ Basic Selenium failed: {e}")
            return None
    
    def tier_4_cloudflare_bypass(self, url, max_attempts=3):
        """Tier 4: Advanced Cloudflare bypass"""
        print("🔄 Tier 4: Attempting Cloudflare bypass...")
        
        for attempt in range(max_attempts):
            print(f"   Attempt {attempt + 1}/{max_attempts}")
            
            strategies = [
                {"headless": True, "disable_js": True},
                {"headless": False, "disable_js": False},
                {"headless": True, "disable_js": False}
            ]
            
            strategy = strategies[attempt % len(strategies)]
            
            try:
                chrome_options = Options()
                if strategy["headless"]:
                    chrome_options.add_argument("--headless")
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--window-size=1920,1080")
                chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                chrome_options.add_experimental_option('useAutomationExtension', False)
                
                if strategy["disable_js"]:
                    chrome_options.add_argument("--disable-javascript")
                
                try:
                    service = Service('/opt/homebrew/bin/chromedriver')
                    driver = webdriver.Chrome(service=service, options=chrome_options)
                except:
                    from webdriver_manager.chrome import ChromeDriverManager
                    service = Service(ChromeDriverManager().install())
                    driver = webdriver.Chrome(service=service, options=chrome_options)
                
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                
                driver.get(url)
                time.sleep(10)
                
                page_source = driver.page_source
                title = driver.title
                
                if self.detect_cloudflare_block(page_source, title):
                    print("   ⚠️ Still on Cloudflare, waiting...")
                    time.sleep(15)
                    page_source = driver.page_source
                    title = driver.title
                    
                    if self.detect_cloudflare_block(page_source, title):
                        print("   ❌ Still blocked by Cloudflare")
                        driver.quit()
                        continue
                
                print("✅ Cloudflare bypass successful!")
                driver.quit()
                return page_source
                
            except Exception as e:
                print(f"   ❌ Error: {e}")
                if 'driver' in locals():
                    driver.quit()
                continue
        
        print("❌ All Cloudflare bypass attempts failed")
        return None
    
    def scrape_church_efficiently(self, church_name, url):
        """Main method: Try all tiers in order of efficiency"""
        
        print(f"🏛️ Efficient Tiered Scraping: {church_name}")
        print(f"🌐 URL: {url}")
        print("=" * 60)
        
        start_time = time.time()
        
        # Tier 1: Requests
        content = self.tier_1_requests(url)
        if content:
            # Tier 2: Claude extraction
            schedule_data = self.tier_2_claude_extraction(church_name, content)
            if schedule_data:
                duration = time.time() - start_time
                print(f"✅ SUCCESS: Tier 1+2 completed in {duration:.2f} seconds")
                return schedule_data
        
        # Tier 3: Basic Selenium
        content = self.tier_3_selenium(url)
        if content:
            # Try Claude extraction again
            schedule_data = self.tier_2_claude_extraction(church_name, content)
            if schedule_data:
                duration = time.time() - start_time
                print(f"✅ SUCCESS: Tier 3+2 completed in {duration:.2f} seconds")
                return schedule_data
        
        # Tier 4: Cloudflare bypass
        content = self.tier_4_cloudflare_bypass(url)
        if content:
            # Try Claude extraction again
            schedule_data = self.tier_2_claude_extraction(church_name, content)
            if schedule_data:
                duration = time.time() - start_time
                print(f"✅ SUCCESS: Tier 4+2 completed in {duration:.2f} seconds")
                return schedule_data
        
        duration = time.time() - start_time
        print(f"❌ FAILED: All tiers attempted in {duration:.2f} seconds")
        return None

def test_efficient_tiered_scraper():
    """Test the efficient tiered scraper"""
    
    scraper = EfficientTieredScraper()
    
    # Test churches
    test_churches = [
        {
            "name": "Holy Rosary Catholic Church",
            "url": "https://www.hrccrichmond.org/",
            "expected_tier": "1-2"  # Should work with requests + Claude
        }
    ]
    
    results = []
    
    for i, church in enumerate(test_churches, 1):
        print(f"\n🧪 TEST {i}: {church['name']}")
        print(f"🌐 URL: {church['url']}")
        print(f"🎯 Expected tier: {church['expected_tier']}")
        print("-" * 50)
        
        start_time = time.time()
        
        try:
            schedule_data = scraper.scrape_church_efficiently(church['name'], church['url'])
            
            duration = time.time() - start_time
            
            if schedule_data:
                confidence = schedule_data.get('confidence_score', 0)
                mass_schedule = schedule_data.get('mass_schedule', {})
                confession_schedule = schedule_data.get('confession_schedule', {})
                
                has_mass_times = any(mass_schedule.get(day, []) for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'])
                has_confession_times = confession_schedule.get('regular_times', []) or confession_schedule.get('by_appointment', False)
                
                result = {
                    "church": church['name'],
                    "url": church['url'],
                    "success": True,
                    "duration": round(duration, 2),
                    "confidence": confidence,
                    "has_mass_times": has_mass_times,
                    "has_confession_times": has_confession_times,
                    "schedule_data": schedule_data
                }
                
                print(f"✅ SUCCESS: {church['name']}")
                print(f"   Duration: {duration:.2f} seconds")
                print(f"   Confidence: {confidence:.2f}")
                print(f"   Mass Times: {'Yes' if has_mass_times else 'No'}")
                print(f"   Confession Times: {'Yes' if has_confession_times else 'No'}")
                
            else:
                result = {
                    "church": church['name'],
                    "url": church['url'],
                    "success": False,
                    "duration": round(duration, 2),
                    "error": "No schedule data extracted"
                }
                
                print(f"❌ FAILED: {church['name']}")
                print(f"   Duration: {duration:.2f} seconds")
            
            results.append(result)
            
        except Exception as e:
            result = {
                "church": church['name'],
                "url": church['url'],
                "success": False,
                "duration": round(time.time() - start_time, 2),
                "error": str(e)
            }
            
            print(f"❌ ERROR: {church['name']}")
            print(f"   Error: {e}")
            
            results.append(result)
        
        # Add delay between tests
        if i < len(test_churches):
            print("⏳ Waiting 3 seconds before next test...")
            time.sleep(3)
    
    # Print summary
    print(f"\n📊 EFFICIENT TIERED SCRAPER SUMMARY")
    print("=" * 60)
    
    successful_tests = [r for r in results if r['success']]
    failed_tests = [r for r in results if not r['success']]
    
    print(f"Total Tests: {len(results)}")
    print(f"Successful: {len(successful_tests)}")
    print(f"Failed: {len(failed_tests)}")
    print(f"Success Rate: {len(successful_tests)/len(results)*100:.1f}%")
    
    if successful_tests:
        avg_duration = sum(r['duration'] for r in successful_tests) / len(successful_tests)
        avg_confidence = sum(r['confidence'] for r in successful_tests) / len(successful_tests)
        print(f"Average Duration: {avg_duration:.2f} seconds")
        print(f"Average Confidence: {avg_confidence:.2f}")
    
    print(f"\n✅ SUCCESSFUL EXTRACTIONS:")
    for result in successful_tests:
        print(f"   - {result['church']} (Confidence: {result['confidence']:.2f}, Duration: {result['duration']:.2f}s)")
    
    if failed_tests:
        print(f"\n❌ FAILED EXTRACTIONS:")
        for result in failed_tests:
            print(f"   - {result['church']}: {result.get('error', 'Unknown error')}")
    
    # Save results
    with open('test_data/efficient_tiered_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to: test_data/efficient_tiered_results.json")
    
    return results

if __name__ == "__main__":
    test_efficient_tiered_scraper() 