#!/usr/bin/env python3
"""
Test Claude Integration
"""

from claude_schedule_extractor import ClaudeScheduleExtractor

def test_claude():
    extractor = ClaudeScheduleExtractor()
    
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
    
    print("Testing Claude extraction...")
    result = extractor.extract_schedule_comprehensive("St. Thomas Aquinas", test_content)
    
    print("Result:")
    import json
    print(json.dumps(result, indent=2))
    
    if result and result.get('confidence_score', 0) > 0.5:
        print("✅ Claude extraction working properly!")
        return True
    else:
        print("❌ Claude extraction failed or low confidence")
        return False

if __name__ == "__main__":
    test_claude() 