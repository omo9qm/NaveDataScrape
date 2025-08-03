#!/usr/bin/env python3
"""
Test Selenium scraper on previously blocked websites
"""

import os
from dotenv import load_dotenv
from virginia_selenium_scraper import VirginiaSeleniumScraper

# Load environment variables
load_dotenv()

def test_selenium_on_blocked_sites():
    """Test Selenium on some previously blocked websites"""
    
    # Sample of previously blocked websites from our results
    test_churches = [
        {
            'name': 'Test Church 1',
            'website': 'https://www.stbernpar.org/',  # St. Bernadette Catholic Church
            'address': 'Test Address'
        },
        {
            'name': 'Test Church 2', 
            'website': 'https://www.sainttheresaparish.com/',  # Saint Theresa Catholic Church
            'address': 'Test Address'
        },
        {
            'name': 'Test Church 3',
            'website': 'https://www.stjohntheevangelist.org/',  # St. John the Evangelist Catholic Church
            'address': 'Test Address'
        }
    ]
    
    scraper = VirginiaSeleniumScraper()
    
    # Setup Selenium driver
    selenium_available = scraper.setup_selenium_driver()
    if not selenium_available:
        print("❌ Selenium not available, cannot test")
        return
    
    print("🧪 TESTING SELENIUM ON BLOCKED WEBSITES")
    print("="*50)
    
    try:
        for i, church in enumerate(test_churches, 1):
            print(f"\n[{i}/{len(test_churches)}] Testing: {church['name']}")
            print(f"   Website: {church['website']}")
            
            # Try to scrape with Selenium
            content = scraper.scrape_website_content(church)
            
            if content:
                print(f"   ✅ SUCCESS! Content length: {len(content)} characters")
                print(f"   📄 Preview: {content[:200]}...")
            else:
                print(f"   ❌ FAILED to scrape content")
            
            print("-" * 40)
    
    finally:
        # Clean up
        scraper.cleanup_selenium_driver()
    
    print("\n🎯 Test completed!")

if __name__ == "__main__":
    test_selenium_on_blocked_sites() 