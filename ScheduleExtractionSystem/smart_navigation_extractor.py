#!/usr/bin/env python3
"""
Smart Navigation Schedule Extractor
Intelligently navigates church websites to find schedule data efficiently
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
import re

class SmartNavigationExtractor:
    def __init__(self):
        self.extractor = ClaudeScheduleExtractor()
        
    def detect_cloudflare_block(self, page_source, title):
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
    
    def setup_selenium_driver(self, headless=True):
        """Setup Selenium Chrome driver with anti-detection measures"""
        try:
            chrome_options = Options()
            if headless:
                chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Additional anti-detection measures
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-images")  # Faster loading
            chrome_options.add_argument("--disable-javascript")  # Sometimes helps bypass Cloudflare
            
            try:
                service = Service('/opt/homebrew/bin/chromedriver')
                driver = webdriver.Chrome(service=service, options=chrome_options)
            except:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to remove webdriver property
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("✅ Selenium driver initialized with anti-detection measures")
            return driver
        except Exception as e:
            print(f"❌ Failed to initialize Selenium driver: {e}")
            return None
    
    def bypass_cloudflare_with_selenium(self, url, max_attempts=3):
        """Attempt to bypass Cloudflare using various Selenium strategies"""
        
        for attempt in range(max_attempts):
            print(f"🔄 Cloudflare bypass attempt {attempt + 1}/{max_attempts}")
            
            # Try different strategies
            strategies = [
                {"headless": True, "disable_js": True},
                {"headless": False, "disable_js": False},  # Non-headless might work better
                {"headless": True, "disable_js": False}
            ]
            
            strategy = strategies[attempt % len(strategies)]
            
            driver = None
            try:
                # Setup driver with current strategy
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
                
                # Execute script to remove webdriver property
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                
                print(f"🌐 Loading URL with strategy: {strategy}")
                driver.get(url)
                
                # Wait for page to load
                time.sleep(5)
                
                # Check if we're still on Cloudflare
                page_source = driver.page_source
                title = driver.title
                
                if self.detect_cloudflare_block(page_source, title):
                    print("⚠️ Still on Cloudflare page, waiting longer...")
                    time.sleep(15)  # Wait longer for Cloudflare to clear
                    
                    # Check again
                    page_source = driver.page_source
                    title = driver.title
                    
                    if self.detect_cloudflare_block(page_source, title):
                        print("❌ Still blocked by Cloudflare")
                        driver.quit()
                        continue
                
                print("✅ Successfully bypassed Cloudflare!")
                
                # Get final page content
                final_page_source = driver.page_source
                driver.quit()
                
                return final_page_source
                
            except Exception as e:
                print(f"❌ Error in attempt {attempt + 1}: {e}")
                if driver:
                    driver.quit()
                continue
        
        print("❌ All Cloudflare bypass attempts failed")
        return None
    
    def analyze_navigation_structure(self, soup, base_url):
        """Analyze the website navigation to find the most promising schedule-related pages"""
        
        # Priority keywords for schedule-related pages (ordered by importance)
        priority_keywords = [
            # High priority - direct schedule pages
            ("mass", 10), ("confession", 10), ("schedule", 10), ("times", 10),
            ("liturgy", 9), ("worship", 9), ("services", 9),
            
            # Medium priority - sacraments and general info
            ("sacraments", 7), ("reconciliation", 7), ("adoration", 7),
            ("about", 6), ("parish", 6), ("information", 6),
            
            # Lower priority - general pages that might contain schedules
            ("ministry", 5), ("formation", 5), ("resources", 5),
            ("contact", 4), ("bulletin", 4), ("news", 4)
        ]
        
        # Find all navigation links
        nav_links = []
        
        # Look for navigation elements
        nav_selectors = [
            'nav', 'nav a', '.nav a', '.navigation a', '.menu a', 
            '.navbar a', '.header a', 'ul a', '.nav-menu a'
        ]
        
        for selector in nav_selectors:
            links = soup.select(selector)
            for link in links:
                if link.get('href'):
                    nav_links.append(link)
        
        # Also get all links as fallback
        all_links = soup.find_all('a', href=True)
        
        # Score each link based on relevance
        scored_links = []
        
        for link in set(nav_links + all_links):  # Remove duplicates
            href = link.get('href', '').lower()
            link_text = link.get_text().lower().strip()
            
            # Skip empty or non-relevant links
            if not href or href.startswith('#') or href.startswith('javascript:'):
                continue
                
            # Calculate relevance score
            score = 0
            matched_keywords = []
            
            for keyword, weight in priority_keywords:
                if keyword in link_text or keyword in href:
                    score += weight
                    matched_keywords.append(keyword)
            
            # Bonus for exact matches
            exact_matches = [
                "mass", "confession", "schedule", "times", "liturgy", "worship",
                "sacraments", "reconciliation", "adoration"
            ]
            
            for exact in exact_matches:
                if exact in link_text or exact in href:
                    score += 5  # Bonus for exact matches
            
            # Only include links with some relevance
            if score > 0:
                # Build full URL
                if href.startswith('http'):
                    full_url = href
                elif href.startswith('/'):
                    full_url = base_url.rstrip('/') + href
                else:
                    full_url = base_url.rstrip('/') + '/' + href
                
                scored_links.append({
                    'url': full_url,
                    'text': link_text,
                    'score': score,
                    'keywords': matched_keywords
                })
        
        # Sort by score (highest first) and remove duplicates
        scored_links.sort(key=lambda x: x['score'], reverse=True)
        
        # Remove duplicate URLs
        seen_urls = set()
        unique_links = []
        for link in scored_links:
            if link['url'] not in seen_urls:
                seen_urls.add(link['url'])
                unique_links.append(link)
        
        return unique_links[:5]  # Return top 5 most promising links
    
    def scrape_with_smart_navigation(self, url):
        """Scrape website with intelligent navigation to find schedule data"""
        
        print("🌐 Attempting to scrape main page...")
        
        # First try with requests (faster)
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
            
            # Check if we got blocked by Cloudflare
            if self.detect_cloudflare_block(response.text, ""):
                print("⚠️ Cloudflare detected with requests, switching to Selenium...")
                main_content = self.bypass_cloudflare_with_selenium(url)
                if not main_content:
                    print("❌ Failed to bypass Cloudflare")
                    return None, None
            else:
                print("✅ Successfully loaded with requests")
                main_content = response.text
                
        except Exception as e:
            print(f"⚠️ Requests failed: {e}")
            print("🔄 Trying Selenium...")
            main_content = self.bypass_cloudflare_with_selenium(url)
            if not main_content:
                print("❌ Selenium also failed")
                return None, None
        
        # Parse the main content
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
        
        # Analyze navigation structure
        print("🔍 Analyzing navigation structure...")
        promising_links = self.analyze_navigation_structure(soup, url)
        
        print(f"📋 Found {len(promising_links)} promising navigation links:")
        for i, link in enumerate(promising_links):
            print(f"  {i+1}. {link['text']} (score: {link['score']}, keywords: {link['keywords']})")
            print(f"     URL: {link['url']}")
        
        # Visit the most promising pages
        additional_content = ""
        
        for i, link in enumerate(promising_links[:3]):  # Visit top 3
            try:
                print(f"\n📄 Visiting page {i+1}: {link['text']}")
                print(f"   URL: {link['url']}")
                
                # Try requests first for additional pages
                try:
                    response = requests.get(link['url'], headers=headers, timeout=10)
                    if not self.detect_cloudflare_block(response.text, ""):
                        page_source = response.text
                        print("   ✅ Loaded with requests")
                    else:
                        print("   ⚠️ Cloudflare detected, using Selenium...")
                        page_source = self.bypass_cloudflare_with_selenium(link['url'])
                        if not page_source:
                            print("   ❌ Failed to load page")
                            continue
                except:
                    print("   ⚠️ Requests failed, using Selenium...")
                    page_source = self.bypass_cloudflare_with_selenium(link['url'])
                    if not page_source:
                        print("   ❌ Failed to load page")
                        continue
                
                page_soup = BeautifulSoup(page_source, 'html.parser')
                
                # Remove script and style elements
                for script in page_soup(["script", "style"]):
                    script.decompose()
                
                page_text = page_soup.get_text()
                
                # Clean up whitespace
                lines = (line.strip() for line in page_text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                page_text = ' '.join(chunk for chunk in chunks if chunk)
                
                additional_content += f"\n\n--- PAGE {i+1}: {link['text']} ---\n"
                additional_content += f"URL: {link['url']}\n"
                additional_content += page_text[:3000]  # Limit each page to 3000 chars
                
                print(f"   ✅ Scraped ({len(page_text)} characters)")
                
            except Exception as e:
                print(f"   ❌ Error: {e}")
                continue
        
        return main_text, additional_content
    
    def extract_schedule_comprehensive(self, church_name: str, url: str):
        """Extract schedule using smart navigation"""
        
        print(f"🏛️ Smart Navigation Schedule Extraction")
        print(f"Church: {church_name}")
        print(f"Website: {url}")
        print("=" * 60)
        
        # Scrape with smart navigation
        main_content, additional_content = self.scrape_with_smart_navigation(url)
        
        if not main_content:
            print("❌ Failed to scrape website")
            return None
        
        print(f"\n📊 Content Summary:")
        print(f"Main page: {len(main_content)} characters")
        print(f"Additional pages: {len(additional_content)} characters")
        
        # Check for schedule keywords in additional content
        print(f"\n🔍 Schedule keywords found in additional content:")
        keywords = ["confession", "reconciliation", "adoration", "mass", "schedule", "times"]
        found_keywords = []
        
        for keyword in keywords:
            if keyword.lower() in additional_content.lower():
                found_keywords.append(keyword)
                print(f"  ✅ {keyword}")
        
        if not found_keywords:
            print("  ❌ No schedule keywords found")
        
        # Extract schedule using Claude
        print(f"\n🤖 Extracting schedule with Claude...")
        
        try:
            schedule_data = self.extractor.extract_schedule_comprehensive(church_name, main_content, additional_content)
            
            print("📊 Extraction Results:")
            print(json.dumps(schedule_data, indent=2))
            
            # Check results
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
                
            return schedule_data
            
        except Exception as e:
            print(f"❌ Error during extraction: {e}")
            return None

def test_smart_navigation():
    """Test the smart navigation extractor"""
    
    extractor = SmartNavigationExtractor()
    
    # Test with St. John's in Leesburg
    church_name = "St. John the Apostle Catholic Church"
    church_url = "https://saintjohnleesburg.org/"
    
    result = extractor.extract_schedule_comprehensive(church_name, church_url)
    
    return result

if __name__ == "__main__":
    test_smart_navigation() 