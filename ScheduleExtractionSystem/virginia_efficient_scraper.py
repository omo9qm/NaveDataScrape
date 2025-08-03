#!/usr/bin/env python3
"""
Efficient Virginia Church Scraper
Uses strategic postal code selection to minimize API calls while maintaining coverage
"""

import os
import json
import requests
import time
import csv
from bs4 import BeautifulSoup
import googlemaps
from openai import OpenAI
from dotenv import load_dotenv
import pandas as pd
import re
import math
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

# Load environment variables
load_dotenv()

class VirginiaEfficientScraper:
    def __init__(self):
        """Initialize the efficient Virginia scraper"""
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
    
    def cleanup_selenium_driver(self):
        """Clean up Selenium driver"""
        if self.selenium_driver:
            try:
                self.selenium_driver.quit()
                print("✅ Selenium driver cleaned up")
            except Exception as e:
                print(f"⚠️ Error cleaning up Selenium driver: {e}")
    
    def get_strategic_virginia_postal_codes(self):
        """Get strategic Virginia postal codes based on population centers"""
        # Population-based approach: 3-5 postal codes per major city/town
        # Richmond gets more due to size and density
        
        strategic_codes = {
            # Richmond Metro (largest city) - 8 postal codes
            'richmond': [
                '23220',  # Downtown Richmond
                '23221',  # North Richmond
                '23223',  # East Richmond
                '23226',  # West Richmond
                '23227',  # South Richmond
                '23228',  # Henrico (suburb)
                '23229',  # Henrico (suburb)
                '23235',  # Chesterfield (suburb)
            ],
            
            # Northern Virginia (DC Metro) - 5 postal codes
            'northern_va': [
                '22030',  # Fairfax
                '22060',  # McLean
                '22101',  # Alexandria
                '22201',  # Arlington
                '22301',  # Alexandria
            ],
            
            # Hampton Roads - 5 postal codes
            'hampton_roads': [
                '23450',  # Virginia Beach
                '23501',  # Norfolk
                '23601',  # Newport News
                '23661',  # Hampton
                '23701',  # Portsmouth
            ],
            
            # Charlottesville - 3 postal codes
            'charlottesville': [
                '22901',  # Downtown Charlottesville
                '22902',  # University area
                '22903',  # North Charlottesville
            ],
            
            # Roanoke - 3 postal codes
            'roanoke': [
                '24011',  # Downtown Roanoke
                '24012',  # North Roanoke
                '24013',  # South Roanoke
            ],
            
            # Blacksburg - 2 postal codes
            'blacksburg': [
                '24060',  # Downtown Blacksburg
                '24061',  # Virginia Tech area
            ],
            
            # Lynchburg - 3 postal codes
            'lynchburg': [
                '24501',  # Downtown Lynchburg
                '24502',  # North Lynchburg
                '24503',  # South Lynchburg
            ],
            
            # Winchester - 2 postal codes
            'winchester': [
                '22601',  # Downtown Winchester
                '22602',  # North Winchester
            ],
            
            # Fredericksburg - 2 postal codes
            'fredericksburg': [
                '22401',  # Downtown Fredericksburg
                '22405',  # North Fredericksburg
            ],
            
            # Harrisonburg - 2 postal codes
            'harrisonburg': [
                '22801',  # Downtown Harrisonburg
                '22802',  # JMU area
            ],
            
            # Staunton - 1 postal code
            'staunton': [
                '24401',  # Downtown Staunton
            ],
            
            # Waynesboro - 1 postal code
            'waynesboro': [
                '22980',  # Downtown Waynesboro
            ],
            
            # Danville - 2 postal codes
            'danville': [
                '24540',  # Downtown Danville
                '24541',  # North Danville
            ],
            
            # Martinsville - 1 postal code
            'martinsville': [
                '24112',  # Downtown Martinsville
            ],
            
            # Bristol - 1 postal code
            'bristol': [
                '24201',  # Downtown Bristol
            ],
            
            # Abingdon - 1 postal code
            'abingdon': [
                '24210',  # Downtown Abingdon
            ],
            
            # Radford - 1 postal code
            'radford': [
                '24141',  # Downtown Radford
            ],
            
            # Christiansburg - 1 postal code
            'christiansburg': [
                '24073',  # Downtown Christiansburg
            ],
            
            # Salem - 1 postal code
            'salem': [
                '24153',  # Downtown Salem
            ],
            
            # Covington - 1 postal code
            'covington': [
                '24426',  # Downtown Covington
            ],
            
            # Lexington - 1 postal code
            'lexington': [
                '24450',  # Downtown Lexington
            ],
            
            # Buena Vista - 1 postal code
            'buena_vista': [
                '24416',  # Downtown Buena Vista
            ],
            
            # Clifton Forge - 1 postal code
            'clifton_forge': [
                '24422',  # Downtown Clifton Forge
            ],
            
            # Front Royal - 1 postal code
            'front_royal': [
                '22630',  # Downtown Front Royal
            ],
            
            # Culpeper - 1 postal code
            'culpeper': [
                '22701',  # Downtown Culpeper
            ],
            
            # Warrenton - 1 postal code
            'warrenton': [
                '20186',  # Downtown Warrenton
            ],
            
            # Manassas - 2 postal codes
            'manassas': [
                '20110',  # Downtown Manassas
                '20111',  # North Manassas
            ],
            
            # Woodbridge - 1 postal code
            'woodbridge': [
                '22191',  # Downtown Woodbridge
            ],
            
            # Stafford - 1 postal code
            'stafford': [
                '22554',  # Downtown Stafford
            ],
            
            # Williamsburg - 2 postal codes
            'williamsburg': [
                '23185',  # Downtown Williamsburg
                '23188',  # College area
            ],
            
            # Petersburg - 1 postal code
            'petersburg': [
                '23803',  # Downtown Petersburg
            ],
            
            # Hopewell - 1 postal code
            'hopewell': [
                '23860',  # Downtown Hopewell
            ],
            
            # Colonial Heights - 1 postal code
            'colonial_heights': [
                '23834',  # Downtown Colonial Heights
            ],
            
            # Emporia - 1 postal code
            'emporia': [
                '23847',  # Downtown Emporia
            ],
            
            # South Boston - 1 postal code
            'south_boston': [
                '24592',  # Downtown South Boston
            ],
            
            # Farmville - 1 postal code
            'farmville': [
                '23901',  # Downtown Farmville
            ],
            
            # Appomattox - 1 postal code
            'appomattox': [
                '24522',  # Downtown Appomattox
            ],
            
            # Bedford - 1 postal code
            'bedford': [
                '24523',  # Downtown Bedford
            ],
            
            # Rocky Mount - 1 postal code
            'rocky_mount': [
                '24151',  # Downtown Rocky Mount
            ],
            
            # Galax - 1 postal code
            'galax': [
                '24333',  # Downtown Galax
            ],
            
            # Wytheville - 1 postal code
            'wytheville': [
                '24382',  # Downtown Wytheville
            ],
            
            # Pulaski - 1 postal code
            'pulaski': [
                '24301',  # Downtown Pulaski
            ],
            
            # Blacksburg - 1 postal code (already covered above)
            # 'blacksburg': ['24060'],
            
            # Radford - 1 postal code (already covered above)
            # 'radford': ['24141'],
            
            # Christiansburg - 1 postal code (already covered above)
            # 'christiansburg': ['24073'],
            
            # Salem - 1 postal code (already covered above)
            # 'salem': ['24153'],
            
            # Roanoke - 3 postal codes (already covered above)
            # 'roanoke': ['24011', '24012', '24013'],
            
            # Lynchburg - 3 postal codes (already covered above)
            # 'lynchburg': ['24501', '24502', '24503'],
            
            # Charlottesville - 3 postal codes (already covered above)
            # 'charlottesville': ['22901', '22902', '22903'],
            
            # Richmond - 8 postal codes (already covered above)
            # 'richmond': ['23220', '23221', '23223', '23226', '23227', '23228', '23229', '23235'],
            
            # Northern Virginia - 5 postal codes (already covered above)
            # 'northern_va': ['22030', '22060', '22101', '22201', '22301'],
            
            # Hampton Roads - 5 postal codes (already covered above)
            # 'hampton_roads': ['23450', '23501', '23601', '23661', '23701'],
            
            # Winchester - 2 postal codes (already covered above)
            # 'winchester': ['22601', '22602'],
            
            # Fredericksburg - 2 postal codes (already covered above)
            # 'fredericksburg': ['22401', '22405'],
            
            # Harrisonburg - 2 postal codes (already covered above)
            # 'harrisonburg': ['22801', '22802'],
            
            # Staunton - 1 postal code (already covered above)
            # 'staunton': ['24401'],
            
            # Waynesboro - 1 postal code (already covered above)
            # 'waynesboro': ['22980'],
            
            # Danville - 2 postal codes (already covered above)
            # 'danville': ['24540', '24541'],
            
            # Martinsville - 1 postal code (already covered above)
            # 'martinsville': ['24112'],
            
            # Bristol - 1 postal code (already covered above)
            # 'bristol': ['24201'],
            
            # Abingdon - 1 postal code (already covered above)
            # 'abingdon': ['24210'],
            
            # Radford - 1 postal code (already covered above)
            # 'radford': ['24141'],
            
            # Christiansburg - 1 postal code (already covered above)
            # 'christiansburg': ['24073'],
            
            # Salem - 1 postal code (already covered above)
            # 'salem': ['24153'],
            
            # Covington - 1 postal code (already covered above)
            # 'covington': ['24426'],
            
            # Lexington - 1 postal code (already covered above)
            # 'lexington': ['24450'],
            
            # Buena Vista - 1 postal code (already covered above)
            # 'buena_vista': ['24416'],
            
            # Clifton Forge - 1 postal code (already covered above)
            # 'clifton_forge': ['24422'],
            
            # Front Royal - 1 postal code (already covered above)
            # 'front_royal': ['22630'],
            
            # Culpeper - 1 postal code (already covered above)
            # 'culpeper': ['22701'],
            
            # Warrenton - 1 postal code (already covered above)
            # 'warrenton': ['20186'],
            
            # Manassas - 2 postal codes (already covered above)
            # 'manassas': ['20110', '20111'],
            
            # Woodbridge - 1 postal code (already covered above)
            # 'woodbridge': ['22191'],
            
            # Stafford - 1 postal code (already covered above)
            # 'stafford': ['22554'],
            
            # Williamsburg - 2 postal codes (already covered above)
            # 'williamsburg': ['23185', '23188'],
            
            # Petersburg - 1 postal code (already covered above)
            # 'petersburg': ['23803'],
            
            # Hopewell - 1 postal code (already covered above)
            # 'hopewell': ['23860'],
            
            # Colonial Heights - 1 postal code (already covered above)
            # 'colonial_heights': ['23834'],
            
            # Emporia - 1 postal code (already covered above)
            # 'emporia': ['23847'],
            
            # South Boston - 1 postal code (already covered above)
            # 'south_boston': ['24592'],
            
            # Farmville - 1 postal code (already covered above)
            # 'farmville': ['23901'],
            
            # Appomattox - 1 postal code (already covered above)
            # 'appomattox': ['24522'],
            
            # Bedford - 1 postal code (already covered above)
            # 'bedford': ['24523'],
            
            # Rocky Mount - 1 postal code (already covered above)
            # 'rocky_mount': ['24151'],
            
            # Galax - 1 postal code (already covered above)
            # 'galax': ['24333'],
            
            # Wytheville - 1 postal code (already covered above)
            # 'wytheville': ['24382'],
            
            # Pulaski - 1 postal code (already covered above)
            # 'pulaski': ['24301'],
        }
        
        return strategic_codes
    
    def search_postal_code_for_churches(self, postal_code):
        """Search for Catholic churches in a specific postal code"""
        churches = []
        
        # Search queries for Catholic churches
        queries = [
            "Catholic Church",
            "Roman Catholic Church", 
            "Catholic Parish"
        ]
        
        for query in queries:
            try:
                # Search for places using location-based search
                # First, get the coordinates for the postal code
                geocode_result = self.gmaps.geocode(f"{postal_code}, VA, USA")
                
                if geocode_result:
                    location = geocode_result[0]['geometry']['location']
                    
                    # Search for places with larger radius to reduce overlap
                    places_result = self.gmaps.places(
                        query,
                        location=location,
                        radius=35000,  # 35 mile radius to reduce overlap
                        type='church'
                    )
                else:
                    print(f"   ⚠️ Could not geocode postal code {postal_code}")
                    continue
                
                if places_result.get('results'):
                    print(f"      Found {len(places_result['results'])} places for '{query}'")
                    for place in places_result['results']:
                        # Get detailed information
                        place_details = self.gmaps.place(
                            place['place_id'],
                            fields=['name', 'formatted_address', 'geometry', 'website', 'formatted_phone_number', 'rating']
                        )
                        
                        if place_details.get('result'):
                            church = {
                                'name': place_details['result'].get('name', ''),
                                'address': place_details['result'].get('formatted_address', ''),
                                'latitude': place_details['result']['geometry']['location']['lat'],
                                'longitude': place_details['result']['geometry']['location']['lng'],
                                'website': place_details['result'].get('website', ''),
                                'phone': place_details['result'].get('formatted_phone_number', ''),
                                'rating': place_details['result'].get('rating', ''),
                                'postal_code': postal_code,
                                'query': query,
                                'place_id': place['place_id']
                            }
                            churches.append(church)
                            print(f"        📍 {church['name']} - {church['address']}")
                else:
                    print(f"      No places found for '{query}'")
                
                # Rate limiting
                time.sleep(1)
                
            except Exception as e:
                print(f"⚠️ Error searching {postal_code} for '{query}': {e}")
                continue
        
        return churches
    
    def is_catholic_church(self, name, website_content=None):
        """Check if a church is Catholic"""
        name_lower = name.lower()
        
        # Catholic indicators
        catholic_indicators = [
            'catholic', 'roman catholic', 'st.', 'saint', 'our lady', 'sacred heart',
            'holy family', 'holy trinity', 'holy cross', 'holy name', 'holy spirit',
            'holy rosary', 'holy angels', 'holy redeemer', 'holy savior', 'holy mother',
            'immaculate conception', 'assumption', 'ascension', 'resurrection',
            'nativity', 'epiphany', 'visitation', 'annunciation', 'incarnation',
            'transfiguration', 'corpus christi', 'christ the king', 'sacred heart',
            'st. thomas', 'st. mary', 'st. joseph', 'st. peter', 'st. paul',
            'st. john', 'st. james', 'st. andrew', 'st. patrick', 'st. francis',
            'st. anthony', 'st. michael', 'st. gabriel', 'st. raphael', 'st. luke',
            'st. mark', 'st. matthew', 'st. stephen', 'st. lawrence', 'st. vincent',
            'st. dominic', 'st. benedict', 'st. augustine', 'st. jerome', 'st. gregory',
            'st. ambrose', 'st. basil', 'st. john the baptist', 'st. john the evangelist',
            'st. mary magdalene', 'st. elizabeth', 'st. catherine', 'st. margaret',
            'st. anne', 'st. clare', 'st. teresa', 'st. rose', 'st. lucy', 'st. agnes',
            'st. cecilia', 'st. monica', 'st. rita', 'st. judy', 'st. philomena',
            'st. bernadette', 'st. therese', 'st. faustina', 'st. maximilian kolbe',
            'st. padre pio', 'st. mother teresa', 'st. john paul ii', 'st. john xxiii',
            'st. pius', 'st. leo', 'st. gregory', 'st. damian', 'st. cosmas',
            'st. sebastian', 'st. christopher', 'st. george', 'st. nicholas',
            'st. valentine', 'st. patrick', 'st. bridget', 'st. scholastica',
            'st. hildegard', 'st. edith stein', 'st. kateri tekakwitha',
            'st. juan diego', 'st. martin de porres', 'st. rose of lima',
            'st. elizabeth ann seton', 'st. francis de sales', 'st. vincent de paul',
            'st. louis de montfort', 'st. alphonsus', 'st. bonaventure',
            'st. thomas aquinas', 'st. albert the great', 'st. anselm',
            'st. bernard', 'st. dominic', 'st. francis of assisi',
            'st. clare of assisi', 'st. anthony of padua', 'st. bonaventure',
            'st. catherine of siena', 'st. teresa of avila', 'st. john of the cross',
            'st. ignatius loyola', 'st. francis xavier', 'st. peter canisius',
            'st. robert bellarmine', 'st. aloysius gonzaga', 'st. stanislaus kostka',
            'st. edmund campion', 'st. thomas more', 'st. john fisher',
            'st. margaret mary', 'st. gemma galgani', 'st. maria goretti',
            'st. gianna beretta molla', 'st. josephine bahkita', 'st. katharine drexel',
            'st. elizabeth ann seton', 'st. rose philippine duchesne',
            'st. theodora guerin', 'st. frances xavier cabrini',
            'st. marianne cope', 'st. damien of molokai', 'st. junipero serra',
            'st. francis solano', 'st. martin of tours', 'st. nicholas of myra',
            'st. ambrose', 'st. augustine', 'st. jerome', 'st. gregory the great',
            'st. leo the great', 'st. gregory of nazianzus', 'st. basil the great',
            'st. athanasius', 'st. cyril of alexandria', 'st. john chrysostom',
            'st. ephrem', 'st. isidore of seville', 'st. bede the venerable',
            'st. anselm of canterbury', 'st. bernard of clairvaux',
            'st. dominic de guzman', 'st. francis of assisi', 'st. clare of assisi',
            'st. anthony of padua', 'st. bonaventure', 'st. thomas aquinas',
            'st. albert the great', 'st. catherine of siena', 'st. teresa of avila',
            'st. john of the cross', 'st. ignatius of loyola', 'st. francis xavier',
            'st. peter canisius', 'st. robert bellarmine', 'st. aloysius gonzaga',
            'st. stanislaus kostka', 'st. edmund campion', 'st. thomas more',
            'st. john fisher', 'st. margaret mary alacoque', 'st. gemma galgani',
            'st. maria goretti', 'st. gianna beretta molla', 'st. josephine bahkita',
            'st. katharine drexel', 'st. elizabeth ann seton', 'st. rose philippine duchesne',
            'st. theodora guerin', 'st. frances xavier cabrini', 'st. marianne cope',
            'st. damien of molokai', 'st. junipero serra', 'st. francis solano',
            'st. martin of tours', 'st. nicholas of myra', 'st. ambrose',
            'st. augustine', 'st. jerome', 'st. gregory the great', 'st. leo the great',
            'st. gregory of nazianzus', 'st. basil the great', 'st. athanasius',
            'st. cyril of alexandria', 'st. john chrysostom', 'st. ephrem',
            'st. isidore of seville', 'st. bede the venerable', 'st. anselm of canterbury',
            'st. bernard of clairvaux', 'st. dominic de guzman', 'st. francis of assisi',
            'st. clare of assisi', 'st. anthony of padua', 'st. bonaventure',
            'st. thomas aquinas', 'st. albert the great', 'st. catherine of siena',
            'st. teresa of avila', 'st. john of the cross', 'st. ignatius of loyola',
            'st. francis xavier', 'st. peter canisius', 'st. robert bellarmine',
            'st. aloysius gonzaga', 'st. stanislaus kostka', 'st. edmund campion',
            'st. thomas more', 'st. john fisher', 'st. margaret mary alacoque',
            'st. gemma galgani', 'st. maria goretti', 'st. gianna beretta molla',
            'st. josephine bahkita', 'st. katharine drexel', 'st. elizabeth ann seton',
            'st. rose philippine duchesne', 'st. theodora guerin', 'st. frances xavier cabrini',
            'st. marianne cope', 'st. damien of molokai', 'st. junipero serra',
            'st. francis solano', 'st. martin of tours', 'st. nicholas of myra'
        ]
        
        # Check if name contains Catholic indicators
        for indicator in catholic_indicators:
            if indicator in name_lower:
                return True
        
        # If we have website content, check for Catholic indicators
        if website_content:
            content_lower = website_content.lower()
            if 'catholic church' in content_lower or 'roman catholic' in content_lower:
                return True
            # Check for non-Catholic indicators
            non_catholic_indicators = ['anglican', 'episcopal', 'orthodox', 'protestant', 'baptist', 'methodist', 'lutheran', 'presbyterian']
            for indicator in non_catholic_indicators:
                if indicator in content_lower:
                    return False
        
        return False
    
    def scrape_website_content(self, church):
        """Scrape church website content"""
        if not church.get('website'):
            return None
        
        try:
            # Try requests first
            response = self.session.get(church['website'], timeout=30)
            if response.status_code == 200:
                return response.text
            
            # Fallback to Selenium if needed
            return self.scrape_with_selenium(church)
            
        except Exception as e:
            print(f"⚠️ Error scraping {church['name']}: {e}")
            return None
    
    def scrape_with_selenium(self, church):
        """Scrape website using Selenium"""
        if not self.selenium_driver:
            self.setup_selenium_driver()
        
        try:
            self.selenium_driver.get(church['website'])
            WebDriverWait(self.selenium_driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            time.sleep(3)
            return self.selenium_driver.page_source
        except Exception as e:
            print(f"   ⚠️ Selenium failed for {church['name']}: {e}")
            return None
    
    def setup_selenium_driver(self):
        """Setup Selenium Chrome driver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            service = Service("/opt/homebrew/bin/chromedriver")
            self.selenium_driver = webdriver.Chrome(service=service, options=chrome_options)
            self.selenium_driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("✅ Selenium driver initialized")
            return True
        except Exception as e:
            print(f"❌ Failed to initialize Selenium driver: {e}")
            return False
    
    def extract_schedule_with_chatgpt(self, church_name, website_content):
        """Extract schedule information using Claude for superior understanding"""
        try:
            # Import the extractors
            from improved_schedule_extractor import ImprovedScheduleExtractor
            from claude_schedule_extractor import ClaudeScheduleExtractor
            
            # Try Claude first for better accuracy
            try:
                print(f"   🤖 Using Claude for extraction...")
                claude_extractor = ClaudeScheduleExtractor()
                schedule_data = claude_extractor.extract_schedule_comprehensive(church_name, website_content)
                
                if schedule_data and schedule_data.get('confidence_score', 0) > 0.1:
                    print(f"   ✅ Claude extraction successful (confidence: {schedule_data.get('confidence_score', 0):.2f})")
                    # Apply additional validation
                    validated_data = self.validate_schedule_data(schedule_data, church_name)
                    return validated_data
                else:
                    print(f"   ⚠️ Claude extraction low confidence: {schedule_data.get('confidence_score', 0):.2f}")
            except Exception as e:
                print(f"   ⚠️ Claude extraction failed: {e}")
            
            # Fallback to improved ChatGPT extractor
            try:
                print(f"   🤖 Falling back to ChatGPT extraction...")
                extractor = ImprovedScheduleExtractor()
                schedule_data = extractor.extract_schedule_comprehensive(church_name, website_content)
                
                if schedule_data:
                    print(f"   ✅ ChatGPT extraction successful")
                    # Apply additional validation
                    validated_data = self.validate_schedule_data(schedule_data, church_name)
                    return validated_data
                else:
                    print(f"   ⚠️ ChatGPT extraction returned empty data")
                    return None
            except Exception as e:
                print(f"   ⚠️ Improved extractor failed: {e}")
                
        except ImportError as e:
            # Fallback to original method if extractors not available
            print(f"   ⚠️ Extractors not available ({e}), using fallback method")
            return self.extract_schedule_fallback(church_name, website_content)
        except Exception as e:
            print(f"   ❌ Error with extraction: {e}")
            return self.extract_schedule_fallback(church_name, website_content)
    
    def extract_schedule_fallback(self, church_name, website_content):
        """Fallback extraction method"""
        try:
            max_content_length = 8000
            if len(website_content) > max_content_length:
                website_content = website_content[:max_content_length] + "..."
            
            prompt = f"""
            Extract mass, confession, and adoration schedules from this Catholic parish website content.
            
            Parish Name: {church_name}
            
            Website Content:
            {website_content}
            
            CRITICAL INSTRUCTIONS:
            1. MASS TIMES: Look for "Mass", "Eucharist", "Liturgy", "Sunday Mass", "Daily Mass", "Weekend Mass"
            2. CONFESSION TIMES: Look for "Confession", "Reconciliation", "Penance", "Sacrament of Reconciliation"
            3. ADORATION TIMES: Look for "Adoration", "Eucharistic Adoration", "Exposition", "Benediction", "Holy Hour"
            
            IMPORTANT: These are THREE DIFFERENT types of services. Do NOT mix them up:
            - Mass is the main worship service with Eucharist
            - Confession is the sacrament of reconciliation (usually 30-60 minutes)
            - Adoration is prayer before the exposed Eucharist (can be hours long)
            
            Look for specific keywords and context to distinguish between them.
            
            Please extract and format the schedule information in JSON format with the following structure:
            {{
                "mass_sunday": ["time1", "time2"],
                "mass_monday": ["time1"],
                "mass_tuesday": ["time1"],
                "mass_wednesday": ["time1"],
                "mass_thursday": ["time1"],
                "mass_friday": ["time1"],
                "mass_saturday": ["time1"],
                "mass_special_notes": "any special notes",
                "confession_sunday": ["time1"],
                "confession_monday": ["time1"],
                "confession_tuesday": ["time1"],
                "confession_wednesday": ["time1"],
                "confession_thursday": ["time1"],
                "confession_friday": ["time1"],
                "confession_saturday": ["time1"],
                "confession_special_notes": "any special notes",
                "adoration_sunday": ["time1"],
                "adoration_monday": ["time1"],
                "adoration_tuesday": ["time1"],
                "adoration_wednesday": ["time1"],
                "adoration_thursday": ["time1"],
                "adoration_friday": ["time1"],
                "adoration_saturday": ["time1"],
                "adoration_special_notes": "any special notes"
            }}
            
            VALIDATION RULES:
            - If you find the same times for mass and adoration, that's likely wrong - adoration is usually longer
            - If you find the same times for mass and confession, that's likely wrong - they're different services
            - Confession times are usually shorter (30-60 minutes) than mass times
            - Adoration can be hours long (e.g., "9 AM - 5 PM")
            - Mass is usually 30-60 minutes
            - If unsure about a time, use empty array []
            
            If no information is found for a particular day or service, use an empty array [].
            Return only the JSON, no additional text.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",  # Using GPT-4 for better accuracy
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.1
            )
            
            schedule_text = response.choices[0].message.content.strip()
            
            try:
                schedule_data = json.loads(schedule_text)
                return schedule_data
                
            except json.JSONDecodeError:
                print(f"   ⚠️ Failed to parse ChatGPT response as JSON")
                return None
                
        except Exception as e:
            print(f"   ❌ Error with fallback extraction: {e}")
            return None
    
    def validate_schedule_data(self, schedule_data, church_name):
        """Validate and fix schedule data to catch obvious errors"""
        validated_data = schedule_data.copy()
        
        # Check for obvious errors where different services have identical times
        days = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
        
        for day in days:
            mass_key = f'mass_{day}'
            confession_key = f'confession_{day}'
            adoration_key = f'adoration_{day}'
            
            mass_times = validated_data.get(mass_key, [])
            confession_times = validated_data.get(confession_key, [])
            adoration_times = validated_data.get(adoration_key, [])
            
            # Check if mass and confession have identical times (likely wrong)
            if mass_times and confession_times and mass_times == confession_times:
                print(f"   ⚠️ {church_name}: Mass and confession times identical for {day}, clearing confession")
                validated_data[confession_key] = []
            
            # Check if mass and adoration have identical times (likely wrong)
            if mass_times and adoration_times and mass_times == adoration_times:
                print(f"   ⚠️ {church_name}: Mass and adoration times identical for {day}, clearing adoration")
                validated_data[adoration_key] = []
            
            # Check if confession and adoration have identical times (likely wrong)
            if confession_times and adoration_times and confession_times == adoration_times:
                print(f"   ⚠️ {church_name}: Confession and adoration times identical for {day}, clearing adoration")
                validated_data[adoration_key] = []
        
        return validated_data
    
    def process_church(self, church):
        """Process a single church"""
        print(f"📍 Processing: {church['name']}")
        
        # Check if it's Catholic
        if not self.is_catholic_church(church['name']):
            print(f"   ⚠️ Not Catholic: {church['name']}")
            return None
        
        # Scrape website
        website_content = self.scrape_website_content(church)
        
        if website_content:
            print(f"   ✅ Website scraped ({len(website_content)} characters)")
            
            # Extract schedule with improved accuracy
            try:
                schedule_data = self.extract_schedule_with_chatgpt(church['name'], website_content)
                
                if schedule_data:
                    church.update(schedule_data)
                    church['extraction_confidence'] = 'high'
                    print(f"   ✅ Schedule extracted")
                else:
                    church['extraction_confidence'] = 'low'
                    church['notes'] = 'No schedule data found'
                    print(f"   ⚠️ No schedule data found")
            except Exception as e:
                print(f"   ❌ Schedule extraction error: {e}")
                church['extraction_confidence'] = 'failed'
                church['notes'] = f'Schedule extraction failed: {str(e)}'
        else:
            church['extraction_confidence'] = 'failed'
            church['notes'] = 'Website could not be scraped'
            print(f"   ❌ Website scraping failed")
        
        return church
    
    def run_efficient_search(self, region_name=None):
        """Run the efficient postal code search"""
        print(f"🚀 STARTING EFFICIENT VIRGINIA SEARCH")
        print("=" * 60)
        
        postal_codes = self.get_strategic_virginia_postal_codes()
        
        if region_name:
            if region_name in postal_codes:
                postal_codes = {region_name: postal_codes[region_name]}
            else:
                print(f"❌ Region '{region_name}' not found")
                return
        
        all_churches = []
        successful_churches = []
        failed_churches = []
        
        total_postal_codes = sum(len(codes) for codes in postal_codes.values())
        print(f"📊 Total postal codes to search: {total_postal_codes}")
        print(f"📊 Estimated API calls: {total_postal_codes * 3} (3 queries per postal code)")
        
        for region, codes in postal_codes.items():
            print(f"\n🏛️ SEARCHING REGION: {region.upper()}")
            print(f"   📮 Postal codes: {len(codes)}")
            print("-" * 50)
            
            region_churches = []
            
            for i, postal_code in enumerate(codes):
                try:
                    print(f"   🔍 Searching postal code {i+1}/{len(codes)}: {postal_code}")
                    churches = self.search_postal_code_for_churches(postal_code)
                    region_churches.extend(churches)
                    
                    # Progress update every 10 postal codes
                    if (i + 1) % 10 == 0:
                        print(f"   📊 Progress: {i + 1}/{len(codes)} postal codes processed, found {len(region_churches)} churches so far")
                    
                except Exception as e:
                    print(f"   ❌ Error processing postal code {postal_code}: {e}")
                    continue
            
            print(f"✅ Region {region}: Found {len(region_churches)} churches")
            all_churches.extend(region_churches)
        
        # Remove duplicates
        unique_churches = []
        seen_place_ids = set()
        
        for church in all_churches:
            if church['place_id'] not in seen_place_ids:
                seen_place_ids.add(church['place_id'])
                unique_churches.append(church)
        
        print(f"\n📊 TOTAL CHURCHES FOUND: {len(all_churches)}")
        print(f"📊 UNIQUE CHURCHES: {len(unique_churches)}")
        print(f"📊 DUPLICATES REMOVED: {len(all_churches) - len(unique_churches)}")
        
        # Process churches
        print(f"\n⛪ PROCESSING {len(unique_churches)} CHURCHES")
        print("-" * 50)
        
        for i, church in enumerate(unique_churches):
            try:
                print(f"   🏛️ Processing church {i+1}/{len(unique_churches)}: {church['name']}")
                processed_church = self.process_church(church)
                
                if processed_church:
                    if processed_church['extraction_confidence'] == 'high':
                        successful_churches.append(processed_church)
                        print(f"   ✅ Successfully processed: {church['name']}")
                    else:
                        failed_churches.append(processed_church)
                        print(f"   ⚠️ Partially processed: {church['name']}")
                else:
                    failed_churches.append(church)
                    print(f"   ❌ Failed to process: {church['name']}")
                
                # Progress update every 10 churches
                if (i + 1) % 10 == 0:
                    print(f"   📊 Progress: {i + 1}/{len(unique_churches)} churches processed")
                    print(f"   ✅ Successful: {len(successful_churches)}, ❌ Failed: {len(failed_churches)}")
                
            except Exception as e:
                print(f"   ❌ Error processing church {church['name']}: {e}")
                failed_churches.append(church)
                continue
        
        # Save results
        self.save_results(successful_churches, failed_churches)
        
        print(f"\n🎉 EFFICIENT SEARCH COMPLETE!")
        print(f"   ✅ Successful: {len(successful_churches)}")
        print(f"   ❌ Failed: {len(failed_churches)}")
        
        total_churches = len(successful_churches) + len(failed_churches)
        if total_churches > 0:
            success_rate = (len(successful_churches) / total_churches) * 100
            print(f"   📈 Success rate: {success_rate:.1f}%")
        else:
            print(f"   📈 Success rate: N/A (no churches processed)")
    
    def save_results(self, successful_churches, failed_churches):
        """Save results to files"""
        print(f"\n💾 SAVING RESULTS")
        print("-" * 30)
        
        # Save successful churches
        if successful_churches:
            # CSV
            csv_filename = "data/virginia_efficient_results.csv"
            with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
                if successful_churches:
                    fieldnames = list(successful_churches[0].keys())
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(successful_churches)
            
            # JSON
            json_filename = "data/virginia_efficient_results.json"
            with open(json_filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(successful_churches, jsonfile, indent=2, ensure_ascii=False)
            
            print(f"✅ Saved {len(successful_churches)} successful churches to:")
            print(f"   - {csv_filename}")
            print(f"   - {json_filename}")
        
        # Save failed churches for analysis
        if failed_churches:
            failed_filename = "data/virginia_efficient_failed.json"
            with open(failed_filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(failed_churches, jsonfile, indent=2, ensure_ascii=False)
            print(f"📝 Saved {len(failed_churches)} failed churches to {failed_filename}")

def main():
    """Main function"""
    scraper = VirginiaEfficientScraper()
    
    # Run only Richmond region as requested
    region = "richmond"  # Richmond area
    
    try:
        scraper.run_efficient_search(region)
    except KeyboardInterrupt:
        print("\n⚠️ Search interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        scraper.cleanup_selenium_driver()

if __name__ == "__main__":
    main() 