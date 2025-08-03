#!/usr/bin/env python3
"""
Claude Schedule Extractor
Uses Anthropic Claude API for superior website understanding and schedule extraction
"""

import re
import json
import time
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

class ClaudeScheduleExtractor:
    def __init__(self):
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        self.client = anthropic.Anthropic(api_key=api_key)
        
    def extract_schedule_comprehensive(self, church_name: str, website_content: str, additional_pages_content: str = "") -> Dict:
        """
        Extract schedule using Claude's superior understanding capabilities
        """
        try:
            # Create a comprehensive prompt for Claude
            prompt = self._create_extraction_prompt(church_name, website_content, additional_pages_content)
            
            # Call Claude API
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                temperature=0.1,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            # Parse the response
            extracted_data = self._parse_claude_response(response.content[0].text)
            
            # Apply validation and cleaning
            validated_schedule = self._validate_and_clean_schedule(extracted_data, church_name)
            
            return validated_schedule
            
        except Exception as e:
            print(f"Error in Claude extraction: {e}")
            return self._get_empty_schedule()
    
    def _create_extraction_prompt(self, church_name: str, website_content: str, additional_pages_content: str = "") -> str:
        """
        Create a detailed prompt for Claude with Catholic knowledge and extraction instructions
        """
        additional_content_section = ""
        if additional_pages_content:
            additional_content_section = f"ADDITIONAL PAGES CONTENT (Mass & Confessions, Liturgical pages):\n{additional_pages_content[:4000]}"
        
        return f"""
You are an expert Catholic schedule extractor with deep knowledge of parish websites and Catholic terminology. Your task is to extract Mass, Confession, and Adoration schedules from a parish website.

CHURCH NAME: {church_name}

MAIN WEBSITE CONTENT:
{website_content[:8000]}  # Limit content length for API

{additional_content_section}

CRITICAL EXTRACTION INSTRUCTIONS:

1. **MASS SCHEDULE** - Look for these EXACT terms and patterns:
   - "Mass", "Eucharist", "Liturgy", "Divine Liturgy"
   - "Sunday Mass", "Weekend Mass", "Daily Mass", "Weekday Mass"
   - "Vigil Mass", "Anticipated Mass", "Saturday Vigil"
   - "Holy Day Mass", "Feast Day Mass"
   - Look for time patterns like "9:00 AM Mass", "Mass at 9:00 AM", "9:00 AM"
   - Common sections: "Mass Schedule", "Worship Schedule", "Service Times"

2. **CONFESSION SCHEDULE** - Look for these EXACT terms:
   - "Confession", "Reconciliation", "Penance", "Sacrament of Reconciliation"
   - "Confessions heard", "Confessions available", "Confession times"
   - "Reconciliation Service", "Penance Service"
   - "By appointment", "Call for confession", "Contact priest"
   - Look for time patterns like "Saturday 3:00 PM", "Confessions 3:00-4:00 PM"

3. **ADORATION SCHEDULE** - Look for these EXACT terms:
   - "Eucharistic Adoration", "Adoration", "Exposition"
   - "Adoration of the Blessed Sacrament", "Exposition of the Blessed Sacrament"
   - "Benediction", "Holy Hour", "Perpetual Adoration"
   - "24/7 Adoration", "All-night Adoration"
   - Look for time patterns like "First Friday 7:00 PM", "Adoration 9 AM - 5 PM"

4. **TIME FORMATS TO RECOGNIZE** (be very flexible):
   - "9:00 AM", "9 AM", "9:00am", "9am", "9:00 a.m.", "9 a.m."
   - "6:30 PM", "6:30pm", "6:30 PM", "6:30 p.m.", "6:30 p.m."
   - "Noon", "12:00 PM", "12 PM", "12:00", "12:00 p.m."
   - "Midnight", "12:00 AM", "12 AM", "12:00 a.m."
   - "Quarter past 9", "Half past 6", "Quarter to 7"
   - "9:00-10:00 AM", "9 AM - 10 AM", "9:00 to 10:00 AM"

5. **DAY PATTERNS TO RECOGNIZE**:
   - Full names: Sunday, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday
   - Abbreviations: Sun, Mon, Tue, Wed, Thu, Fri, Sat
   - Groups: "Daily", "Weekdays", "Weekends", "Monday-Friday"
   - Special: "First Friday", "First Saturday", "Holy Days", "Feast Days"

6. **SEARCH STRATEGY**:
   - Look for dedicated schedule sections first
   - Search for "Mass", "Schedule", "Times", "Worship" in headings
   - Look for bullet points, lists, or tables with times
   - Check for "About", "Services", "Worship" pages
   - Look for contact information that might mention confession times

7. **EXTRACTION FORMAT**:
   Return ONLY a JSON object with this exact structure:
   {{
     "mass_schedule": {{
       "sunday": ["8:00 AM", "10:30 AM"],
       "monday": ["8:00 AM"],
       "tuesday": ["8:00 AM"],
       "wednesday": ["8:00 AM"],
       "thursday": ["8:00 AM"],
       "friday": ["8:00 AM"],
       "saturday": ["5:00 PM"],
       "holy_days": ["9:00 AM"]
     }},
     "confession_schedule": {{
       "saturday": ["3:00 PM - 4:00 PM"],
       "by_appointment": true
     }},
     "adoration_schedule": {{
       "first_friday": ["7:00 PM - 8:00 PM"],
       "perpetual": false
     }},
     "extraction_notes": "Brief notes about what was found",
     "confidence_score": 0.95
   }}

8. **IMPORTANT RULES**:
   - If no schedule is found, return empty arrays
   - Use 12-hour format (AM/PM)
   - Standardize times to consistent format
   - Include confidence score (0.0 to 1.0)
   - Only extract Catholic-specific schedules
   - If uncertain, set confidence score lower
   - Return ONLY the JSON, no other text

EXTRACT THE SCHEDULE NOW:
"""

    def _parse_claude_response(self, response_text: str) -> Dict:
        """Parse Claude's response and extract JSON"""
        try:
            # Find JSON in the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                return json.loads(json_str)
            else:
                print("No JSON found in Claude response")
                return self._get_empty_schedule()
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            return self._get_empty_schedule()
        except Exception as e:
            print(f"Response parsing error: {e}")
            return self._get_empty_schedule()

    def _validate_and_clean_schedule(self, schedule_data: Dict, church_name: str) -> Dict:
        """Validate and clean the extracted schedule data"""
        try:
            # Ensure required fields exist
            if 'mass_schedule' not in schedule_data:
                schedule_data['mass_schedule'] = {}
            if 'confession_schedule' not in schedule_data:
                schedule_data['confession_schedule'] = {}
            if 'adoration_schedule' not in schedule_data:
                schedule_data['adoration_schedule'] = {}
            
            # Clean time formats
            schedule_data = self._clean_time_formats(schedule_data)
            
            # Apply common sense validation
            schedule_data = self._apply_common_sense_validation(schedule_data, church_name)
            
            # Add metadata
            schedule_data['church_name'] = church_name
            schedule_data['extraction_method'] = 'claude_ai'
            schedule_data['extraction_timestamp'] = datetime.now().isoformat()
            
            return schedule_data
            
        except Exception as e:
            print(f"Validation error: {e}")
            return self._get_empty_schedule()

    def _clean_time_formats(self, schedule_data: Dict) -> Dict:
        """Standardize time formats across all schedules"""
        def clean_time_list(time_list):
            if not isinstance(time_list, list):
                return []
            cleaned = []
            for time_str in time_list:
                cleaned_time = self._clean_single_time(time_str)
                if cleaned_time:
                    cleaned.append(cleaned_time)
            return cleaned
        
        # Clean mass schedule
        for day in schedule_data.get('mass_schedule', {}):
            schedule_data['mass_schedule'][day] = clean_time_list(schedule_data['mass_schedule'][day])
        
        # Clean confession schedule
        for day in schedule_data.get('confession_schedule', {}):
            if day != 'by_appointment':
                schedule_data['confession_schedule'][day] = clean_time_list(schedule_data['confession_schedule'][day])
        
        # Clean adoration schedule
        for day in schedule_data.get('adoration_schedule', {}):
            if day != 'perpetual':
                schedule_data['adoration_schedule'][day] = clean_time_list(schedule_data['adoration_schedule'][day])
        
        return schedule_data

    def _clean_single_time(self, time_str: str) -> Optional[str]:
        """Clean and standardize a single time string"""
        if not time_str:
            return None
        
        time_str = time_str.strip()
        
        # Handle various time formats
        patterns = [
            (r'(\d{1,2}):(\d{2})\s*(am|pm|AM|PM)', r'\1:\2 \3'),
            (r'(\d{1,2})\s*(am|pm|AM|PM)', r'\1:00 \2'),
            (r'(\d{1,2}):(\d{2})\s*(a\.m\.|p\.m\.|A\.M\.|P\.M\.)', lambda m: f"{m.group(1)}:{m.group(2)} {'AM' if 'A' in m.group(3) else 'PM'}"),
            (r'noon', '12:00 PM'),
            (r'midnight', '12:00 AM'),
        ]
        
        for pattern, replacement in patterns:
            if isinstance(replacement, str):
                time_str = re.sub(pattern, replacement, time_str, flags=re.IGNORECASE)
            else:
                time_str = re.sub(pattern, replacement, time_str, flags=re.IGNORECASE)
        
        # Standardize to uppercase AM/PM
        time_str = re.sub(r'am', 'AM', time_str, flags=re.IGNORECASE)
        time_str = re.sub(r'pm', 'PM', time_str, flags=re.IGNORECASE)
        
        return time_str

    def _apply_common_sense_validation(self, schedule_data: Dict, church_name: str) -> Dict:
        """Apply common sense validation rules"""
        # Ensure Sunday Mass exists (most Catholic churches have Sunday Mass)
        if 'mass_schedule' in schedule_data and 'sunday' in schedule_data['mass_schedule']:
            sunday_masses = schedule_data['mass_schedule']['sunday']
            if not sunday_masses or len(sunday_masses) == 0:
                # Lower confidence if no Sunday Mass found
                schedule_data['confidence_score'] = schedule_data.get('confidence_score', 0.5) * 0.7
        
        # Validate time ranges
        for day in schedule_data.get('mass_schedule', {}):
            times = schedule_data['mass_schedule'][day]
            if isinstance(times, list):
                for time_str in times:
                    if time_str and not re.match(r'\d{1,2}:\d{2}\s*(AM|PM)', time_str):
                        # Invalid time format
                        schedule_data['confidence_score'] = schedule_data.get('confidence_score', 0.5) * 0.8
        
        return schedule_data

    def _get_empty_schedule(self) -> Dict:
        """Return an empty schedule structure"""
        return {
            "church_name": "",
            "extraction_method": "claude_ai",
            "extraction_timestamp": datetime.now().isoformat(),
            "mass_schedule": {
                "sunday": [],
                "monday": [],
                "tuesday": [],
                "wednesday": [],
                "thursday": [],
                "friday": [],
                "saturday": [],
                "holy_days": []
            },
            "confession_schedule": {
                "saturday": [],
                "by_appointment": False
            },
            "adoration_schedule": {
                "first_friday": [],
                "perpetual": False
            },
            "extraction_notes": "No schedule information found",
            "confidence_score": 0.0
        }

def test_claude_extractor():
    """Test the Claude extractor with sample data"""
    extractor = ClaudeScheduleExtractor()
    
    sample_content = """
    Mass Schedule:
    Sunday: 8:00 AM, 10:30 AM, 5:00 PM
    Monday-Friday: 8:00 AM
    Saturday: 5:00 PM Vigil Mass
    
    Confessions:
    Saturday: 3:00 PM - 4:00 PM
    By appointment
    
    Adoration:
    First Friday: 7:00 PM - 8:00 PM
    """
    
    result = extractor.extract_schedule_comprehensive("St. Mary's Catholic Church", sample_content)
    print("Test Result:")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    test_claude_extractor() 