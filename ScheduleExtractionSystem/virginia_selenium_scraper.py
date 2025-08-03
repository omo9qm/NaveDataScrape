#!/usr/bin/env python3
"""
Virginia Selenium-Enhanced Church Scraper
Uses requests first, then Selenium fallback for blocked websites
"""

import os
import json
import requests
import time
from bs4 import BeautifulSoup
import googlemaps
from openai import OpenAI
from dotenv import load_dotenv
import pandas as pd
from tqdm import tqdm
import re
import math
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

# Load environment variables
load_dotenv()

class VirginiaSeleniumScraper:
    def __init__(self):
        """Initialize the Virginia Selenium-enhanced scraper"""
        self.gmaps = googlemaps.Client(key=os.getenv('GOOGLE_MAPS_API_KEY'))
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        self.results = []
        self.selenium_driver = None
        
        # Create data directory
        os.makedirs('data', exist_ok=True)
    
    def setup_selenium_driver(self):
        """Setup Selenium Chrome driver with stealth options"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Run without GUI
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Use system ChromeDriver (installed via brew)
            try:
                service = Service("/opt/homebrew/bin/chromedriver")
                self.selenium_driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                print(f"   ⚠️ System ChromeDriver failed: {e}")
                # Fallback to webdriver-manager
                try:
                    service = Service(ChromeDriverManager().install())
                    self.selenium_driver = webdriver.Chrome(service=service, options=chrome_options)
                except Exception as e2:
                    print(f"   ❌ WebDriver manager also failed: {e2}")
                    raise e
            
            # Execute script to remove webdriver property
            self.selenium_driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("✅ Selenium driver initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to initialize Selenium driver: {e}")
            print("💡 Make sure Chrome/Chromium is installed")
            return False
    
    def cleanup_selenium_driver(self):
        """Clean up Selenium driver"""
        if self.selenium_driver:
            try:
                self.selenium_driver.quit()
                print("✅ Selenium driver cleaned up")
            except Exception as e:
                print(f"⚠️ Error cleaning up Selenium driver: {e}")
    
    def calculate_virginia_regions(self):
        """
        Calculate 15 evenly spaced regions to cover Virginia
        Virginia approximate bounds: 36.5°N to 39.5°N, 75.2°W to 83.7°W
        """
        print("🗺️ CALCULATING VIRGINIA REGIONS")
        print("="*50)
        
        # Virginia bounds (approximate)
        lat_min, lat_max = 36.5, 39.5  # North-South
        lng_min, lng_max = -83.7, -75.2  # East-West
        
        print(f"Virginia bounds:")
        print(f"   Latitude: {lat_min}° to {lat_max}° (3.0° span)")
        print(f"   Longitude: {lng_min}° to {lng_max}° (8.5° span)")
        
        # Calculate optimal grid: 3x5 = 15 regions
        lat_regions = 3
        lng_regions = 5
        
        lat_step = (lat_max - lat_min) / lat_regions
        lng_step = (lng_max - lng_min) / lng_regions
        
        print(f"\nGrid configuration:")
        print(f"   Latitude divisions: {lat_regions} (step: {lat_step:.3f}°)")
        print(f"   Longitude divisions: {lng_regions} (step: {lng_step:.3f}°)")
        print(f"   Total regions: {lat_regions * lng_regions}")
        
        # Generate region centers
        regions = []
        region_id = 1
        
        for lat_idx in range(lat_regions):
            for lng_idx in range(lng_regions):
                # Calculate center of this region
                lat_center = lat_min + (lat_idx + 0.5) * lat_step
                lng_center = lng_min + (lng_idx + 0.5) * lng_step
                
                # Calculate region bounds
                lat_start = lat_min + lat_idx * lat_step
                lat_end = lat_min + (lat_idx + 1) * lat_step
                lng_start = lng_min + lng_idx * lng_step
                lng_end = lng_min + (lng_idx + 1) * lng_step
                
                region = {
                    'id': region_id,
                    'center_lat': lat_center,
                    'center_lng': lng_center,
                    'bounds': {
                        'lat_min': lat_start,
                        'lat_max': lat_end,
                        'lng_min': lng_start,
                        'lng_max': lng_end
                    },
                    'grid_position': (lat_idx + 1, lng_idx + 1)
                }
                
                regions.append(region)
                region_id += 1
        
        print(f"\n📋 Generated {len(regions)} regions:")
        for region in regions:
            grid_pos = region['grid_position']
            print(f"   Region {region['id']:2d} (Grid {grid_pos[0]},{grid_pos[1]}): "
                  f"({region['center_lat']:.3f}, {region['center_lng']:.3f})")
        
        return regions
    
    def search_region_for_churches(self, region):
        """Search a specific region for Catholic churches using multiple search points"""
        print(f"\n🔍 SEARCHING REGION {region['id']}")
        print(f"   Center: {region['center_lat']:.3f}, {region['center_lng']:.3f}")
        print(f"   Grid Position: {region['grid_position']}")
        print("-" * 50)
        
        churches = []
        
        # Calculate region dimensions
        lat_span = region['bounds']['lat_max'] - region['bounds']['lat_min']
        lng_span = region['bounds']['lng_max'] - region['bounds']['lng_min']
        
        # Convert to miles (approximate)
        lat_miles = lat_span * 69  # 69 miles per degree latitude
        lng_miles = lng_span * 69 * math.cos(math.radians(region['center_lat']))  # Adjust for longitude
        
        print(f"   Region size: {lat_miles:.1f} × {lng_miles:.1f} miles")
        
        # Create multiple search points within the region for complete coverage
        # Use a 25-mile search radius, so we need search points every 35-40 miles
        search_radius_miles = 25
        search_radius_meters = int(search_radius_miles * 1609.34)
        
        # Calculate number of search points needed
        lat_points = max(2, int(lat_miles / 35) + 1)  # At least 2 points, more if region is large
        lng_points = max(2, int(lng_miles / 35) + 1)
        
        print(f"   Search radius: {search_radius_miles} miles ({search_radius_meters} meters)")
        print(f"   Search points: {lat_points} × {lng_points} = {lat_points * lng_points} total")
        
        # Generate search points
        search_points = []
        for lat_idx in range(lat_points):
            for lng_idx in range(lng_points):
                # Calculate search point within region bounds
                lat_point = region['bounds']['lat_min'] + (lat_idx + 0.5) * (lat_span / lat_points)
                lng_point = region['bounds']['lng_min'] + (lng_idx + 0.5) * (lng_span / lng_points)
                search_points.append((lat_point, lng_point))
        
        print(f"   Search points: {len(search_points)}")
        for i, (lat, lng) in enumerate(search_points):
            print(f"      Point {i+1}: ({lat:.3f}, {lng:.3f})")
        
        # Search queries for this region - optimized (fewer, more effective queries)
        search_queries = [
            "Catholic Church",
            "Roman Catholic Church", 
            "Catholic Parish"
        ]
        
        # Search from each point in the region (reduced to just 1 point for efficiency)
        search_points = search_points[:1]  # Only use center point to avoid repetition
        
        for point_idx, (search_lat, search_lng) in enumerate(search_points):
            print(f"\n   📍 SEARCH POINT {point_idx + 1}/{len(search_points)}: ({search_lat:.3f}, {search_lng:.3f})")
            
            for query in search_queries:
                try:
                    print(f"      🔎 Searching: '{query}'")
                    
                    # Use places() for more comprehensive results
                    places_result = self.gmaps.places(
                        query=query,
                        location=(search_lat, search_lng),
                        radius=search_radius_meters
                    )
                    
                    found_count = 0
                    for place in places_result.get('results', []):
                        place_id = place.get('place_id')
                        if place_id:
                            try:
                                # Get detailed place information
                                place_details = self.gmaps.place(
                                    place_id, 
                                    fields=['name', 'formatted_address', 'formatted_phone_number', 
                                           'website', 'url', 'geometry', 'place_id', 'rating', 'user_ratings_total']
                                )
                                
                                church_data = {
                                    'name': place_details.get('result', {}).get('name', place.get('name', '')),
                                    'address': place_details.get('result', {}).get('formatted_address', place.get('formatted_address', '')),
                                    'phone': place_details.get('result', {}).get('formatted_phone_number', place.get('formatted_phone_number', '')),
                                    'website': place_details.get('result', {}).get('website', ''),
                                    'google_url': place_details.get('result', {}).get('url', ''),
                                    'place_id': place_id,
                                    'latitude': place_details.get('result', {}).get('geometry', {}).get('location', {}).get('lat', ''),
                                    'longitude': place_details.get('result', {}).get('geometry', {}).get('location', {}).get('lng', ''),
                                    'rating': place_details.get('result', {}).get('rating', ''),
                                    'user_ratings_total': place_details.get('result', {}).get('user_ratings_total', ''),
                                    'region_id': region['id'],
                                    'region_center': f"{region['center_lat']:.3f}, {region['center_lng']:.3f}",
                                    'grid_position': f"{region['grid_position'][0]},{region['grid_position'][1]}",
                                    'source': f'virginia_region_{region["id"]}_{query.lower().replace(" ", "_")}'
                                }
                                
                                # Check if it's a Catholic church (more inclusive during discovery)
                                is_catholic = self.is_catholic_church(church_data['name'])
                                
                                if church_data['website'] and is_catholic:
                                    churches.append(church_data)
                                    found_count += 1
                                    print(f"         ✅ Found: {church_data['name']}")
                                elif church_data['website'] and not is_catholic:
                                    print(f"         ⚠️ Filtered out (not Catholic): {church_data['name']}")
                                elif not church_data['website'] and is_catholic:
                                    print(f"         ⚠️ Filtered out (no website): {church_data['name']}")
                                else:
                                    print(f"         ❌ Filtered out (no website + not Catholic): {church_data['name']}")
                                
                                time.sleep(0.2)  # Respect API limits
                                
                            except Exception as e:
                                print(f"         ❌ Error getting details: {e}")
                                continue
                    
                    print(f"         📊 Found {found_count} churches for '{query}'")
                    
                    time.sleep(0.5)  # Delay between queries
                    
                except Exception as e:
                    print(f"         ❌ Error searching {query}: {e}")
                    continue
        
        print(f"   📊 Region {region['id']} total: {len(churches)} churches")
        return churches
    
    def is_catholic_church(self, name, website_content=None):
        """Check if a church name indicates it's Catholic, with optional website content verification"""
        name_lower = name.lower()
        
        # Catholic indicators (expanded)
        catholic_indicators = [
            'catholic', 'roman catholic', 'st.', 'saint', 'our lady', 
            'holy', 'sacred heart', 'immaculate', 'assumption', 'annunciation',
            'st mary', 'st joseph', 'st john', 'st peter', 'st paul',
            'cathedral', 'basilica', 'shrine', 'thomas aquinas', 'aquinas',
            'st thomas', 'saint thomas', 'st. thomas', 'saint thomas aquinas',
            'church of the incarnation', 'church of the epiphany', 'church of the visitation',
            'church of the nativity', 'elizabeth ann seton', 'francis de sales',
            'church of the', 'incarnation', 'epiphany', 'visitation', 'nativity'
        ]
        
        # Non-Catholic indicators
        non_catholic_indicators = [
            'baptist', 'methodist', 'presbyterian', 'lutheran', 'episcopal',
            'anglican', 'orthodox', 'mormon', 'jehovah', 'seventh day',
            'christian science', 'unitarian', 'quaker', 'mennonite'
        ]
        
        # If we have website content, check it first for definitive indicators
        if website_content:
            content_lower = website_content.lower()
            
            # Check for Catholic indicators in website content
            if 'catholic church' in content_lower or 'roman catholic' in content_lower:
                return True
            
            # Check for non-Catholic indicators in website content
            for indicator in non_catholic_indicators:
                if indicator in content_lower:
                    return False
        
        # Check for non-Catholic indicators in name first
        for indicator in non_catholic_indicators:
            if indicator in name_lower:
                return False
        
        # Check for Catholic indicators in name
        for indicator in catholic_indicators:
            if indicator in name_lower:
                return True
        
        # If no clear indicators, be more inclusive for churches with "St." or "Saint"
        if 'st.' in name_lower or 'saint' in name_lower:
            return True
        
        # Also include churches that might be Catholic but don't have obvious indicators
        # This is more permissive to catch churches that might be missed
        if 'church' in name_lower and ('catholic' in name_lower or 'parish' in name_lower):
            return True
        
        return False
    
    def scrape_website_content(self, church):
        """Scrape content from a church website using requests first, then Selenium fallback"""
        print(f"🌐 Scraping: {church['name']} - {church['website']}")
        
        # Try requests first (faster)
        content = self.scrape_with_requests(church)
        if content:
            print("   ✅ Success with requests")
            return content
        
        # Fallback to Selenium if requests failed
        if self.selenium_driver:
            print("   🔄 Trying Selenium fallback...")
            content = self.scrape_with_selenium(church)
            if content:
                print("   ✅ Success with Selenium")
                return content
            else:
                print("   ❌ Selenium also failed")
        else:
            print("   ❌ Selenium not available")
        
        return None
    
    def scrape_with_requests(self, church):
        """Try to scrape website content using requests"""
        try:
            response = self.session.get(church['website'], timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Remove script and style elements
                for element in soup(["script", "style"]):
                    element.decompose()
                
                # Get text content
                text_content = soup.get_text()
                
                # Clean up whitespace
                text_content = re.sub(r'\s+', ' ', text_content).strip()
                
                return text_content
            else:
                print(f"   ❌ HTTP {response.status_code}")
                return None
                
        except Exception as e:
            print(f"   ❌ Requests error: {e}")
            return None
    
    def scrape_with_selenium(self, church):
        """Try to scrape website content using Selenium"""
        try:
            # Navigate to the page
            self.selenium_driver.get(church['website'])
            
            # Wait for page to load
            WebDriverWait(self.selenium_driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Additional wait for dynamic content
            time.sleep(3)
            
            # Get the rendered page source
            page_source = self.selenium_driver.page_source
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Remove script and style elements
            for element in soup(["script", "style"]):
                element.decompose()
            
            # Get text content
            text_content = soup.get_text()
            
            # Clean up whitespace
            text_content = re.sub(r'\s+', ' ', text_content).strip()
            
            return text_content
            
        except TimeoutException:
            print(f"   ❌ Selenium timeout")
            return None
        except WebDriverException as e:
            print(f"   ❌ Selenium error: {e}")
            return None
        except Exception as e:
            print(f"   ❌ Selenium unexpected error: {e}")
            return None
    
    def extract_schedule_with_chatgpt(self, church_name, website_content):
        """Extract mass, confession, and adoration schedules using ChatGPT"""
        if not website_content:
            return None
        
        prompt = f"""
Extract Catholic church schedule information from the following website content for {church_name}.

Return ONLY a valid JSON object with this exact structure:
{{
    "mass_times": {{
        "sunday": ["time1", "time2"],
        "monday": ["time1"],
        "tuesday": ["time1"],
        "wednesday": ["time1"],
        "thursday": ["time1"],
        "friday": ["time1"],
        "saturday": ["time1"],
        "special_notes": "any special notes about mass times"
    }},
    "confession_times": {{
        "sunday": ["time1"],
        "monday": ["time1"],
        "tuesday": ["time1"],
        "wednesday": ["time1"],
        "thursday": ["time1"],
        "friday": ["time1"],
        "saturday": ["time1"],
        "special_notes": "any special notes about confession times"
    }},
    "adoration_times": {{
        "sunday": ["time1"],
        "monday": ["time1"],
        "tuesday": ["time1"],
        "wednesday": ["time1"],
        "thursday": ["time1"],
        "friday": ["time1"],
        "saturday": ["time1"],
        "special_notes": "any special notes about adoration times"
    }},
    "extraction_confidence": "high/medium/low",
    "notes": "any additional notes about the schedule"
}}

Website content:
{website_content[:4000]}

Rules:
- Look for mass times, confession times, and adoration times
- Use empty arrays [] if no times found for a day
- Include times in 12-hour format (e.g., "8:00 AM", "5:30 PM")
- Be thorough in searching the content
- Only return valid JSON
"""
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=2000
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse JSON response
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            
            schedule_data = json.loads(content)
            return schedule_data
            
        except Exception as e:
            print(f"   ❌ Error extracting schedule: {e}")
            return None
    
    def process_church(self, church):
        """Process a single church to extract schedule information"""
        print(f"\n🏛️ Processing: {church['name']}")
        print(f"   📍 Address: {church['address']}")
        print(f"   📞 Phone: {church.get('phone', 'No phone')}")
        print(f"   🌐 Website: {church.get('website', 'No website')}")
        print(f"   📍 Coordinates: {church.get('latitude', 'N/A')}, {church.get('longitude', 'N/A')}")
        print(f"   🗺️ Region: {church.get('region_id')} (Grid {church.get('grid_position')})")
        
        if not church.get('website'):
            print("   ❌ No website available")
            return None
        
        # Scrape website content
        website_content = self.scrape_website_content(church)
        
        if not website_content:
            print("   ❌ Website scraping failed")
            return None
        
        print(f"   ✅ Website scraped successfully")
        print(f"   📊 Content length: {len(website_content)} characters")
        
        # Verify this is actually a Catholic church using website content
        is_catholic = self.is_catholic_church(church['name'], website_content)
        if not is_catholic:
            print("   ❌ Website content indicates this is not a Catholic church")
            return None
        
        print("   ✅ Verified as Catholic church via website content")
        
        # Extract schedule with ChatGPT
        schedule_data = self.extract_schedule_with_chatgpt(church['name'], website_content)
        
        if schedule_data:
            print("   ✅ Schedule extracted successfully")
            
            # Display extracted times
            mass_times = schedule_data.get('mass_times', {})
            confession_times = schedule_data.get('confession_times', {})
            adoration_times = schedule_data.get('adoration_times', {})
            
            print("   📅 Mass Times by Day:")
            for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                times = mass_times.get(day, [])
                if times:
                    print(f"      {day.title()}: {times}")
            
            print("   🧎 Confession Times by Day:")
            for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                times = confession_times.get(day, [])
                if times:
                    print(f"      {day.title()}: {times}")
            
            print("   🙏 Adoration Times by Day:")
            for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                times = adoration_times.get(day, [])
                if times:
                    print(f"      {day.title()}: {times}")
            
            print(f"   🎯 Confidence: {schedule_data.get('extraction_confidence', 'unknown')}")
            
            # Combine church data with schedule data
            result = {**church, **schedule_data}
            return result
        else:
            print("   ❌ Schedule extraction failed")
            return None
    
    def process_all_churches(self, churches):
        """Process all churches to extract schedule information"""
        print(f"\n📋 PROCESSING {len(churches)} CHURCHES")
        print("="*60)
        
        successful = []
        failed = []
        
        for i, church in enumerate(tqdm(churches, desc="Processing churches"), 1):
            print(f"\n[{i}/{len(churches)}] Processing church...")
            
            result = self.process_church(church)
            
            if result:
                successful.append(result)
            else:
                failed.append(church)
            
            time.sleep(2)  # Respect rate limits
        
        print(f"\n📊 PROCESSING SUMMARY:")
        print(f"   Total churches: {len(churches)}")
        print(f"   Successful: {len(successful)}")
        print(f"   Failed: {len(failed)}")
        print(f"   Success rate: {len(successful)/len(churches)*100:.1f}%")
        
        return successful, failed
    
    def save_results(self, successful_churches, filename_prefix="virginia_selenium"):
        """Save results to JSON and CSV files"""
        if not successful_churches:
            print("❌ No successful churches to save")
            return
        
        # Save as JSON
        json_filename = f"data/{filename_prefix}_results.json"
        with open(json_filename, 'w') as f:
            json.dump(successful_churches, f, indent=2)
        
        # Save as CSV
        csv_filename = f"data/{filename_prefix}_results.csv"
        
        # Flatten the data for CSV
        flattened_data = []
        for church in successful_churches:
            flat_church = {
                'name': church.get('name', ''),
                'address': church.get('address', ''),
                'phone': church.get('phone', ''),
                'website': church.get('website', ''),
                'latitude': church.get('latitude', ''),
                'longitude': church.get('longitude', ''),
                'place_id': church.get('place_id', ''),
                'rating': church.get('rating', ''),
                'user_ratings_total': church.get('user_ratings_total', ''),
                'region_id': church.get('region_id', ''),
                'region_center': church.get('region_center', ''),
                'grid_position': church.get('grid_position', ''),
                'source': church.get('source', ''),
                'extraction_confidence': church.get('extraction_confidence', ''),
                'notes': church.get('notes', '')
            }
            
            # Add mass times by day
            mass_times = church.get('mass_times', {})
            for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                flat_church[f'mass_{day}'] = str(mass_times.get(day, []))
            flat_church['mass_special_notes'] = mass_times.get('special_notes', '')
            
            # Add confession times by day
            confession_times = church.get('confession_times', {})
            for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                flat_church[f'confession_{day}'] = str(confession_times.get(day, []))
            flat_church['confession_special_notes'] = confession_times.get('special_notes', '')
            
            # Add adoration times by day
            adoration_times = church.get('adoration_times', {})
            for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                flat_church[f'adoration_{day}'] = str(adoration_times.get(day, []))
            flat_church['adoration_special_notes'] = adoration_times.get('special_notes', '')
            
            flattened_data.append(flat_church)
        
        df = pd.DataFrame(flattened_data)
        df.to_csv(csv_filename, index=False)
        
        print(f"✅ Saved {len(successful_churches)} churches with schedules")
        print(f"📄 JSON: {json_filename}")
        print(f"📄 CSV: {csv_filename}")

def main():
    """Main function to run the Virginia Selenium-enhanced scraper"""
    scraper = VirginiaSeleniumScraper()
    
    print("🚀 VIRGINIA SELENIUM-ENHANCED CHURCH SCRAPER")
    print("="*60)
    
    # Setup Selenium driver
    selenium_available = scraper.setup_selenium_driver()
    if selenium_available:
        print("🔧 Selenium will be used as fallback for blocked websites")
    else:
        print("⚠️ Selenium not available - will use requests only")
    
    try:
        # Calculate Virginia regions
        regions = scraper.calculate_virginia_regions()
        
        # Search each region
        all_churches = []
        seen_websites = set()
        seen_coordinates = set()
        
        for region in regions:
            print(f"\n{'='*60}")
            churches = scraper.search_region_for_churches(region)
            
            # Remove duplicates based on website URL and coordinates
            for church in churches:
                website = church.get('website', '').lower().strip()
                coords = (church.get('latitude'), church.get('longitude'))
                
                # Check if we've seen this website or these coordinates before
                if website and website not in seen_websites and coords not in seen_coordinates:
                    seen_websites.add(website)
                    seen_coordinates.add(coords)
                    all_churches.append(church)
                elif not website and coords not in seen_coordinates:
                    # If no website, only check coordinates
                    seen_coordinates.add(coords)
                    all_churches.append(church)
            
            print(f"📊 Running total: {len(all_churches)} unique churches")
            
            # Quick progress save (JSON only - much faster)
            if all_churches and region['id'] % 5 == 0:  # Save every 5 regions
                progress_filename = f"data/virginia_selenium_progress_regions_1_to_{region['id']}.json"
                with open(progress_filename, 'w', encoding='utf-8') as f:
                    json.dump(all_churches, f, indent=2, ensure_ascii=False)
                print(f"💾 Progress saved: {progress_filename}")
            
            time.sleep(2)  # Reduced delay between regions
        
        print(f"\n{'='*60}")
        print(f"🎯 SEARCH COMPLETE")
        print(f"   Total unique churches found: {len(all_churches)}")
        
        if all_churches:
            print(f"\n🔍 PROCESSING {len(all_churches)} CHURCHES FOR SCHEDULES")
            print("="*60)
            
            # Process churches to extract schedules
            successful, failed = scraper.process_all_churches(all_churches)
            
            print(f"\n🎯 FINAL RESULTS")
            print(f"   ✅ Successful: {len(successful)} churches")
            print(f"   ❌ Failed: {len(failed)} churches")
            print(f"   📊 Success rate: {len(successful)/(len(successful)+len(failed))*100:.1f}%")
            
            # Save final results
            scraper.save_results(successful, "virginia_selenium_final")
            
            # Show summary by region
            print(f"\n📊 RESULTS BY REGION:")
            region_counts = {}
            for church in successful:
                region_id = church.get('region_id')
                if region_id:
                    region_counts[region_id] = region_counts.get(region_id, 0) + 1
            
            for region_id in sorted(region_counts.keys()):
                print(f"   Region {region_id}: {region_counts[region_id]} churches")
        else:
            print("❌ No churches found in Virginia")
    
    finally:
        # Clean up Selenium driver
        scraper.cleanup_selenium_driver()

if __name__ == "__main__":
    main() 