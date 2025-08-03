#!/usr/bin/env python3
"""
Test Cloudflare Selenium Fallback
Tests the enhanced smart navigation extractor with Cloudflare bypass
"""

from smart_navigation_extractor import SmartNavigationExtractor
import json
import time

def test_cloudflare_bypass():
    """Test Cloudflare bypass with multiple churches"""
    
    # Churches known to have Cloudflare protection
    test_churches = [
        {
            "name": "St. Patrick's Parish",
            "url": "https://stpatrickslexington.com/",
            "expected_keywords": ["mass", "confession", "schedule"]
        }
    ]
    
    extractor = SmartNavigationExtractor()
    
    print("🧪 TESTING CLOUDFLARE BYPASS WITH MULTIPLE CHURCHES")
    print("=" * 70)
    
    results = []
    
    for i, church in enumerate(test_churches, 1):
        print(f"\n🏛️ TEST {i}: {church['name']}")
        print(f"🌐 URL: {church['url']}")
        print("-" * 50)
        
        start_time = time.time()
        
        try:
            # Extract schedule
            schedule_data = extractor.extract_schedule_comprehensive(
                church['name'], 
                church['url']
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            if schedule_data:
                # Check if we got meaningful data
                mass_schedule = schedule_data.get('mass_schedule', {})
                confession_schedule = schedule_data.get('confession_schedule', {})
                adoration_schedule = schedule_data.get('adoration_schedule', {})
                confidence = schedule_data.get('confidence_score', 0)
                
                # Check for expected keywords in the extracted data
                extracted_text = json.dumps(schedule_data).lower()
                found_keywords = []
                for keyword in church['expected_keywords']:
                    if keyword in extracted_text:
                        found_keywords.append(keyword)
                
                # Determine success criteria
                has_mass_times = any(mass_schedule.get(day, []) for day in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'])
                has_confession_times = confession_schedule.get('regular_times', []) or confession_schedule.get('by_appointment', False)
                has_adoration_times = adoration_schedule.get('regular_times', []) or adoration_schedule.get('perpetual', False)
                
                success = has_mass_times or has_confession_times or has_adoration_times
                
                result = {
                    "church": church['name'],
                    "url": church['url'],
                    "success": success,
                    "duration": round(duration, 2),
                    "confidence": confidence,
                    "has_mass_times": has_mass_times,
                    "has_confession_times": has_confession_times,
                    "has_adoration_times": has_adoration_times,
                    "found_keywords": found_keywords,
                    "expected_keywords": church['expected_keywords'],
                    "schedule_data": schedule_data
                }
                
                print(f"✅ SUCCESS: {church['name']}")
                print(f"   Duration: {duration:.2f} seconds")
                print(f"   Confidence: {confidence:.2f}")
                print(f"   Mass Times: {'Yes' if has_mass_times else 'No'}")
                print(f"   Confession Times: {'Yes' if has_confession_times else 'No'}")
                print(f"   Adoration Times: {'Yes' if has_adoration_times else 'No'}")
                print(f"   Found Keywords: {found_keywords}")
                
            else:
                result = {
                    "church": church['name'],
                    "url": church['url'],
                    "success": False,
                    "duration": round(time.time() - start_time, 2),
                    "error": "No schedule data extracted"
                }
                
                print(f"❌ FAILED: {church['name']}")
                print(f"   Duration: {result['duration']:.2f} seconds")
                print(f"   Error: No schedule data extracted")
            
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
            print(f"   Duration: {result['duration']:.2f} seconds")
            print(f"   Error: {e}")
            
            results.append(result)
        
        # Add delay between tests to avoid rate limiting
        if i < len(test_churches):
            print("⏳ Waiting 5 seconds before next test...")
            time.sleep(5)
    
    # Print summary
    print(f"\n📊 TEST SUMMARY")
    print("=" * 70)
    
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
        print(f"   - {result['church']} (Confidence: {result['confidence']:.2f})")
    
    if failed_tests:
        print(f"\n❌ FAILED EXTRACTIONS:")
        for result in failed_tests:
            print(f"   - {result['church']}: {result.get('error', 'Unknown error')}")
    
    # Save results to file
    with open('test_data/cloudflare_bypass_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to: test_data/cloudflare_bypass_results.json")
    
    return results

def test_single_church_cloudflare():
    """Test a single church with detailed Cloudflare bypass logging"""
    
    print("🧪 DETAILED CLOUDFLARE BYPASS TEST")
    print("=" * 50)
    
    # You can change this to test different churches
    church_name = "St. Patrick's Parish"
    church_url = "https://stpatrickslexington.com/"
    
    # Alternative: St. Thomas Aquinas University of Virginia
    # church_name = "St. Thomas Aquinas University of Virginia"
    # church_url = "https://stauva.org/"
    
    extractor = SmartNavigationExtractor()
    
    print(f"🏛️ Testing: {church_name}")
    print(f"🌐 URL: {church_url}")
    print()
    
    # Test the bypass directly
    print("🔄 Testing Cloudflare bypass directly...")
    content = extractor.bypass_cloudflare_with_selenium(church_url)
    
    if content:
        print(f"✅ Bypass successful! Content length: {len(content)} characters")
        
        # Check for church content
        if "mass" in content.lower() or "schedule" in content.lower():
            print("✅ Found church content!")
        else:
            print("⚠️ No obvious church content found")
            
        # Extract schedule
        print("\n🤖 Extracting schedule...")
        schedule_data = extractor.extract_schedule_comprehensive(church_name, church_url)
        
        if schedule_data:
            print("✅ Schedule extraction successful!")
            print(json.dumps(schedule_data, indent=2))
        else:
            print("❌ Schedule extraction failed")
    else:
        print("❌ Cloudflare bypass failed")

if __name__ == "__main__":
    # Run the comprehensive test
    results = test_cloudflare_bypass()
    
    # Also run a detailed single test
    print("\n" + "="*70)
    test_single_church_cloudflare() 