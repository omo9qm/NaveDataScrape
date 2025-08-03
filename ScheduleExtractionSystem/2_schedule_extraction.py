#!/usr/bin/env python3
"""
Schedule Extraction Module
Focused solely on extracting Mass, Confession, and Adoration schedules from church websites
Input: Discovered churches JSON file
Output: Churches with extracted schedule data
"""

import json
import time
import os
from tqdm import tqdm
from claude_schedule_extractor import ClaudeScheduleExtractor
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ScheduleExtractor:
    def __init__(self):
        self.extractor = ClaudeScheduleExtractor()
        self.selenium_driver = None
        
        # Create data directory
        os.makedirs('data', exist_ok=True)
        os.makedirs('data/extraction', exist_ok=True)
    
    def detect_cloudflare_block(self, page_source, title=""):
        """Detect if we're being blocked by Cloudflare"""
        cloudflare_indicators = [
            "Just a moment",
            "Checking your browser",
            "Cloudflare",
            "DDoS protection",
            "Please wait while we verify",
            "Security check"
        ]
        
        for indicator in cloudflare_indicators:
            if indicator.lower() in page_source.lower() or indicator.lower() in title.lower():
                return True
        return False
    
    def tier_1_requests(self, url):
        """Tier 1: Try simple requests first"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            if self.detect_cloudflare_block(response.text, response.url):
                return None, "Cloudflare detected"
            
            return response.text, None
        except Exception as e:
            return None, str(e)
    
    def tier_2_claude_extraction(self, church_name, content):
        """Tier 2: Extract schedule using Claude with improved preprocessing"""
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
            
            # Extract schedule using comprehensive method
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
        """Tier 3: Try basic Selenium"""
        try:
            if not self.selenium_driver:
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                self.selenium_driver = webdriver.Chrome(options=options)
            
            self.selenium_driver.get(url)
            time.sleep(3)
            
            if self.detect_cloudflare_block(self.selenium_driver.page_source, self.selenium_driver.title):
                return None, "Cloudflare detected"
            
            return self.selenium_driver.page_source, None
        except Exception as e:
            return None, str(e)
    
    def tier_4_cloudflare_bypass(self, url, max_attempts=3):
        """Tier 4: Advanced Cloudflare bypass with Selenium"""
        for attempt in range(max_attempts):
            try:
                # Close existing driver
                if self.selenium_driver:
                    self.selenium_driver.quit()
                
                # Setup new driver with anti-detection
                options = Options()
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-blink-features=AutomationControlled')
                options.add_experimental_option("excludeSwitches", ["enable-automation"])
                options.add_experimental_option('useAutomationExtension', False)
                
                # Try both headless and non-headless
                for headless in [True, False]:
                    if headless:
                        options.add_argument('--headless')
                    
                    self.selenium_driver = webdriver.Chrome(options=options)
                    
                    # Remove webdriver property
                    self.selenium_driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                    
                    # Set realistic user agent
                    self.selenium_driver.execute_script("Object.defineProperty(navigator, 'userAgent', {get: () => 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'})")
                    
                    self.selenium_driver.get(url)
                    
                    # Wait for page to load
                    time.sleep(5)
                    
                    # Check if we're still on Cloudflare
                    if "Just a moment" in self.selenium_driver.title or "Cloudflare" in self.selenium_driver.page_source:
                        print("   ⚠️ Still on Cloudflare, waiting...")
                        time.sleep(10)
                        
                        if "Just a moment" in self.selenium_driver.title or "Cloudflare" in self.selenium_driver.page_source:
                            print("   ❌ Still blocked by Cloudflare")
                            self.selenium_driver.quit()
                            continue
                    
                    # Success!
                    print("   ✅ Cloudflare bypass successful!")
                    return self.selenium_driver.page_source, None
                    
            except Exception as e:
                print(f"   ❌ Attempt {attempt + 1} failed: {e}")
                if self.selenium_driver:
                    self.selenium_driver.quit()
        
        return None, "All Cloudflare bypass attempts failed"
    
    def scrape_church_efficiently(self, church_name, url):
        """Scrape church schedule using efficient tiered approach"""
        
        print(f"🔄 Tier 1: Trying requests...")
        
        # Tier 1: Simple requests
        content, error = self.tier_1_requests(url)
        if content and not error:
            print("✅ Requests successful!")
            
            # Tier 2: Claude extraction
            schedule_data = self.tier_2_claude_extraction(church_name, content)
            if schedule_data:
                return schedule_data
        else:
            print(f"❌ Cloudflare detected with requests")
        
        # Tier 3: Basic Selenium
        print("🔄 Tier 3: Trying basic Selenium...")
        content, error = self.tier_3_selenium(url)
        if content and not error:
            print("✅ Basic Selenium successful!")
            
            # Tier 2: Claude extraction
            schedule_data = self.tier_2_claude_extraction(church_name, content)
            if schedule_data:
                return schedule_data
        else:
            print(f"❌ Basic Selenium failed: {error}")
        
        # Tier 4: Cloudflare bypass
        print("🔄 Tier 4: Attempting Cloudflare bypass...")
        content, error = self.tier_4_cloudflare_bypass(url)
        if content and not error:
            print("✅ Cloudflare bypass successful!")
            
            # Tier 2: Claude extraction
            schedule_data = self.tier_2_claude_extraction(church_name, content)
            if schedule_data:
                return schedule_data
        
        return None
    
    def load_discovered_churches(self, filename=None):
        """Load discovered churches from JSON file"""
        
        # If no filename provided, find the most recent discovery file
        if not filename:
            data_dir = "data/discovery"
            if not os.path.exists(data_dir):
                print("❌ No data/discovery directory found")
                return None
            
            # Find the most recent discovery file
            files = [f for f in os.listdir(data_dir) if f.startswith("virginia_churches_discovered_") and f.endswith(".json")]
            
            if not files:
                print("❌ No discovery files found")
                return None
            
            # Sort by timestamp and get the most recent
            latest_file = sorted(files)[-1]
            filename = os.path.join(data_dir, latest_file)
        
        print(f"📂 Loading churches from: {filename}")
        
        with open(filename, 'r') as f:
            data = json.load(f)
        
        churches = data.get('churches', [])
        print(f"📊 Loaded {len(churches)} churches from discovery phase")
        return churches
    
    def extract_all_schedules(self, input_filename=None):
        """Extract schedules from all discovered churches"""
        
        print(f"🚀 SCHEDULE EXTRACTION FROM DISCOVERED CHURCHES")
        print("=" * 60)
        
        # Load discovered churches
        churches = self.load_discovered_churches(input_filename)
        if not churches:
            print("❌ No churches to process")
            return
        
        # Filter churches that have websites
        churches_with_websites = [c for c in churches if c.get('website')]
        churches_without_websites = [c for c in churches if not c.get('website')]
        
        print(f"📊 Churches with websites: {len(churches_with_websites)}")
        print(f"📊 Churches without websites: {len(churches_without_websites)}")
        
        successful_churches = []
        failed_churches = []
        
        # Process churches with websites
        print(f"\n⛪ EXTRACTING SCHEDULES")
        print("-" * 50)
        
        with tqdm(total=len(churches_with_websites), desc="⛪ Processing churches", unit="church") as pbar:
            for i, church in enumerate(churches_with_websites):
                pbar.set_description(f"⛪ {church['name'][:25]}...")
                
                print(f"\n🏛️ Processing: {church['name']}")
                print(f"🌐 Website: {church['website']}")
                
                # Scrape schedule efficiently using tiered approach
                schedule_data = self.scrape_church_efficiently(church['name'], church['website'])
                
                if schedule_data:
                    church['schedule_data'] = schedule_data
                    church['scraping_success'] = True
                    church['scraping_error'] = None
                    successful_churches.append(church)
                    print(f"✅ {church['name']}: Schedule extracted successfully!")
                else:
                    church['schedule_data'] = None
                    church['scraping_success'] = False
                    church['scraping_error'] = "Schedule extraction failed"
                    failed_churches.append(church)
                    print(f"❌ {church['name']}: Schedule extraction failed")
                
                pbar.update(1)
                time.sleep(2)  # Rate limiting between churches
        
        # Add churches without websites to failed list
        for church in churches_without_websites:
            church['schedule_data'] = None
            church['scraping_success'] = False
            church['scraping_error'] = "No website available"
            failed_churches.append(church)
        
        # Save results
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"data/extraction/virginia_schedules_extracted_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump({
                'successful_churches': successful_churches,
                'failed_churches': failed_churches,
                'summary': {
                    'total_churches': len(churches),
                    'churches_with_websites': len(churches_with_websites),
                    'churches_without_websites': len(churches_without_websites),
                    'successful_scrapes': len(successful_churches),
                    'failed_scrapes': len(failed_churches),
                    'success_rate': len(successful_churches)/len(churches_with_websites)*100 if churches_with_websites else 0
                }
            }, f, indent=2)
        
        # Print summary
        print(f"\n📊 SCHEDULE EXTRACTION SUMMARY")
        print("=" * 60)
        print(f"Total Churches: {len(churches)}")
        print(f"Churches with Websites: {len(churches_with_websites)}")
        print(f"Churches without Websites: {len(churches_without_websites)}")
        print(f"Successful Scrapes: {len(successful_churches)}")
        print(f"Failed Scrapes: {len(failed_churches)}")
        print(f"Success Rate: {len(successful_churches)/len(churches_with_websites)*100:.1f}%" if churches_with_websites else "0%")
        print(f"Results saved to: {filename}")
        
        return {
            'successful_churches': successful_churches,
            'failed_churches': failed_churches,
            'all_churches': churches
        }

def main():
    """Main function to extract schedules from discovered churches"""
    
    extractor = ScheduleExtractor()
    results = extractor.extract_all_schedules()
    
    return results

if __name__ == "__main__":
    main() 