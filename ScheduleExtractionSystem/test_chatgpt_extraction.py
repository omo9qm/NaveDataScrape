#!/usr/bin/env python3
"""
Test ChatGPT Extraction
"""

from improved_schedule_extractor import ImprovedScheduleExtractor
import json

def test_chatgpt():
    extractor = ImprovedScheduleExtractor()
    
    # Test with a simple church website content
    test_content = """
    St. Thomas Aquinas Catholic Church
    
    Mass Schedule:
    Sunday: 9:00 AM, 11:00 AM, 5:00 PM
    Monday-Friday: 8:00 AM
    Saturday: 8:00 AM, 5:00 PM (Vigil)
    
    Confession:
    Saturday 3:00 PM - 4:00 PM
    By appointment
    
    Adoration:
    First Friday 7:00 PM - 8:00 PM
    """
    
    print("Testing ChatGPT extraction...")
    result = extractor.extract_schedule_comprehensive("St. Thomas Aquinas", test_content)
    
    print("Result:")
    print(json.dumps(result, indent=2))
    
    if result:
        print("✅ ChatGPT extraction working!")
        return True
    else:
        print("❌ ChatGPT extraction failed")
        return False

if __name__ == "__main__":
    test_chatgpt() 