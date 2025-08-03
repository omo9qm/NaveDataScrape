#!/usr/bin/env python3
"""
Improved Schedule Extractor
Multi-stage extraction with Catholic knowledge, validation, and iterative refinement
"""

import re
import json
import time
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

class ImprovedScheduleExtractor:
    def __init__(self):
        """Initialize the improved schedule extractor"""
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Catholic terminology and patterns
        self.catholic_terms = {
            'mass': [
                'mass', 'eucharist', 'liturgy', 'celebration', 'service',
                'sunday mass', 'daily mass', 'weekend mass', 'vigil mass',
                'anticipated mass', 'weekday mass', 'feast day mass',
                'holy day mass', 'christmas mass', 'easter mass',
                'funeral mass', 'wedding mass', 'baptism mass'
            ],
            'confession': [
                'confession', 'reconciliation', 'penance', 'sacrament of reconciliation',
                'confessions', 'reconciliations', 'penances',
                'sacrament of penance', 'auricular confession',
                'individual confession', 'private confession'
            ],
            'adoration': [
                'adoration', 'eucharistic adoration', 'exposition', 'benediction',
                'holy hour', 'perpetual adoration', 'first friday adoration',
                'exposition of the blessed sacrament', 'blessed sacrament',
                'adoration chapel', 'adoration room'
            ]
        }
        
        # Time patterns
        self.time_patterns = [
            r'\b\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?\b',  # 9:00 AM, 14:30
            r'\b\d{1,2}\s*(?:AM|PM|am|pm)\b',  # 9 AM, 2 PM
            r'\b(?:quarter|half|quarter to|quarter past)\s+\d{1,2}\b',  # quarter past 9
            r'\b(?:noon|midnight|12:00)\b',  # noon, midnight
            r'\b\d{1,2}:\d{2}\s*-\s*\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?\b',  # 9:00-10:00 AM
            r'\b\d{1,2}\s*(?:AM|PM|am|pm)\s*-\s*\d{1,2}\s*(?:AM|PM|am|pm)\b'  # 9 AM - 10 AM
        ]
        
        # Day patterns
        self.day_patterns = {
            'sunday': ['sunday', 'sun', 'sundays'],
            'monday': ['monday', 'mon', 'mondays'],
            'tuesday': ['tuesday', 'tue', 'tues', 'tuesdays'],
            'wednesday': ['wednesday', 'wed', 'wednesdays'],
            'thursday': ['thursday', 'thu', 'thurs', 'thursdays'],
            'friday': ['friday', 'fri', 'fridays'],
            'saturday': ['saturday', 'sat', 'saturdays']
        }
    
    def extract_schedule_comprehensive(self, church_name: str, website_content: str) -> Dict:
        """Comprehensive multi-stage schedule extraction"""
        print(f"🔍 Starting comprehensive extraction for: {church_name}")
        
        # Stage 1: Extract all time-related content
        time_content = self.extract_time_content(website_content)
        print(f"   📅 Found {len(time_content)} time-related sections")
        
        # Stage 2: Classify and extract by service type
        classified_times = self.classify_service_times(time_content)
        
        # Stage 3: Validate and structure
        validated_schedule = self.validate_and_structure(classified_times, church_name)
        
        # Stage 4: Final refinement with ChatGPT
        final_schedule = self.final_chatgpt_refinement(church_name, website_content, validated_schedule)
        
        return final_schedule
    
    def extract_time_content(self, content: str) -> List[str]:
        """Extract all time-related content from website"""
        time_sections = []
        
        # Split content into paragraphs
        paragraphs = content.split('\n')
        
        for paragraph in paragraphs:
            paragraph_lower = paragraph.lower()
            
            # Check if paragraph contains time patterns
            has_time = any(re.search(pattern, paragraph, re.IGNORECASE) for pattern in self.time_patterns)
            
            # Check if paragraph contains day patterns
            has_day = any(any(day in paragraph_lower for day in days) for days in self.day_patterns.values())
            
            # Check if paragraph contains Catholic terms
            has_catholic = any(any(term in paragraph_lower for term in terms) for terms in self.catholic_terms.values())
            
            if has_time and (has_day or has_catholic):
                time_sections.append(paragraph.strip())
        
        return time_sections
    
    def classify_service_times(self, time_sections: List[str]) -> Dict:
        """Classify extracted times by service type"""
        classified = {
            'mass': [],
            'confession': [],
            'adoration': []
        }
        
        for section in time_sections:
            section_lower = section.lower()
            
            # Determine service type based on keywords
            mass_score = sum(1 for term in self.catholic_terms['mass'] if term in section_lower)
            confession_score = sum(1 for term in self.catholic_terms['confession'] if term in section_lower)
            adoration_score = sum(1 for term in self.catholic_terms['adoration'] if term in section_lower)
            
            # Extract times from section
            times = self.extract_times_from_text(section)
            
            if times:
                # Classify based on highest score
                if mass_score > confession_score and mass_score > adoration_score:
                    classified['mass'].extend(times)
                elif confession_score > mass_score and confession_score > adoration_score:
                    classified['confession'].extend(times)
                elif adoration_score > mass_score and adoration_score > confession_score:
                    classified['adoration'].extend(times)
                else:
                    # Default to mass if unclear
                    classified['mass'].extend(times)
        
        return classified
    
    def extract_times_from_text(self, text: str) -> List[str]:
        """Extract time strings from text"""
        times = []
        
        for pattern in self.time_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            times.extend(matches)
        
        return list(set(times))  # Remove duplicates
    
    def validate_and_structure(self, classified_times: Dict, church_name: str) -> Dict:
        """Validate and structure the classified times"""
        schedule = {}
        
        # Initialize schedule structure
        days = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
        for day in days:
            schedule[f'mass_{day}'] = []
            schedule[f'confession_{day}'] = []
            schedule[f'adoration_{day}'] = []
        
        # For now, we'll use a simple approach - ChatGPT will do the heavy lifting
        # This is just to provide structure for the final refinement
        
        return schedule
    
    def final_chatgpt_refinement(self, church_name: str, website_content: str, initial_schedule: Dict) -> Dict:
        """Final refinement using ChatGPT with comprehensive instructions"""
        
        # Create a focused prompt with Catholic knowledge
        prompt = f"""
        You are a Catholic liturgy expert. Extract mass, confession, and adoration schedules from this Catholic parish website.

        PARISH: {church_name}

        WEBSITE CONTENT:
        {website_content[:6000]}...

        CRITICAL CATHOLIC KNOWLEDGE:
        
        MASS TIMES:
        - Look for: "Mass", "Eucharist", "Liturgy", "Celebration", "Service"
        - Common patterns: "Sunday Mass", "Daily Mass", "Weekend Mass", "Vigil Mass"
        - Mass is the main worship service with Eucharist
        - Usually 30-60 minutes long
        - Sunday Mass is the most important
        - Daily Mass is shorter than Sunday Mass
        
        CONFESSION TIMES:
        - Look for: "Confession", "Reconciliation", "Penance", "Sacrament of Reconciliation"
        - Usually 30-60 minutes long
        - Often on Saturdays or before Mass
        - Individual sacrament, not a group service
        - Different from Mass - it's the sacrament of forgiveness
        
        ADORATION TIMES:
        - Look for: "Adoration", "Eucharistic Adoration", "Exposition", "Benediction", "Holy Hour"
        - Can be hours long (e.g., "9 AM - 5 PM")
        - Prayer before the exposed Eucharist
        - Often "Perpetual Adoration" (24/7)
        - Different from Mass - it's prayer time, not a service
        
        VALIDATION RULES:
        1. If the same time appears for Mass and Confession, that's WRONG - they're different services
        2. If the same time appears for Mass and Adoration, that's WRONG - they're different services
        3. Confession is usually shorter than Mass
        4. Adoration can be much longer than Mass
        5. Sunday Mass is usually in the morning
        6. Daily Mass is often in the morning or evening
        7. Confession is often on Saturday afternoon/evening
        
        TIME FORMATS TO RECOGNIZE:
        - "9:00 AM", "9 AM", "9:00", "9:00am"
        - "2:30 PM", "2:30", "2:30pm"
        - "Noon", "Midnight", "12:00"
        - "9:00-10:00 AM", "9 AM - 10 AM"
        - "Quarter past 9", "Half past 2"
        
        EXTRACTION PROCESS:
        1. First, identify ALL time mentions in the content
        2. For each time, determine what service it belongs to
        3. Group by day of the week
        4. Validate that services don't conflict
        5. Format consistently
        
        Return ONLY a JSON object with this exact structure:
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
        
        If no information is found for a particular day or service, use an empty array [].
        Return only the JSON, no additional text.
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",  # Using GPT-4 for better accuracy
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.1  # Low temperature for consistency
            )
            
            schedule_text = response.choices[0].message.content.strip()
            
            # Parse JSON
            schedule_data = json.loads(schedule_text)
            
            # Apply additional validation
            validated_schedule = self.apply_advanced_validation(schedule_data, church_name)
            
            return validated_schedule
            
        except Exception as e:
            print(f"   ❌ Error in ChatGPT refinement: {e}")
            return initial_schedule
    
    def apply_advanced_validation(self, schedule_data: Dict, church_name: str) -> Dict:
        """Apply advanced validation rules"""
        validated = schedule_data.copy()
        
        days = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
        
        for day in days:
            mass_key = f'mass_{day}'
            confession_key = f'confession_{day}'
            adoration_key = f'adoration_{day}'
            
            mass_times = validated.get(mass_key, [])
            confession_times = validated.get(confession_key, [])
            adoration_times = validated.get(adoration_key, [])
            
            # Rule 1: Same times for different services is wrong
            if mass_times and confession_times and mass_times == confession_times:
                print(f"   ⚠️ {church_name}: Mass and confession times identical for {day}, clearing confession")
                validated[confession_key] = []
            
            if mass_times and adoration_times and mass_times == adoration_times:
                print(f"   ⚠️ {church_name}: Mass and adoration times identical for {day}, clearing adoration")
                validated[adoration_key] = []
            
            if confession_times and adoration_times and confession_times == adoration_times:
                print(f"   ⚠️ {church_name}: Confession and adoration times identical for {day}, clearing adoration")
                validated[adoration_key] = []
            
            # Rule 2: Validate time formats
            for service_type in ['mass', 'confession', 'adoration']:
                service_key = f'{service_type}_{day}'
                service_times = validated.get(service_key, [])
                
                cleaned_times = []
                for time_str in service_times:
                    # Clean and validate time format
                    cleaned_time = self.clean_time_format(time_str)
                    if cleaned_time:
                        cleaned_times.append(cleaned_time)
                
                validated[service_key] = cleaned_times
        
        return validated
    
    def clean_time_format(self, time_str: str) -> Optional[str]:
        """Clean and standardize time format"""
        if not time_str:
            return None
        
        # Remove extra whitespace
        time_str = time_str.strip()
        
        # Handle common variations
        time_str = time_str.replace('am', ' AM').replace('pm', ' PM')
        time_str = time_str.replace('a.m.', ' AM').replace('p.m.', ' PM')
        time_str = time_str.replace('a.m', ' AM').replace('p.m', ' PM')
        
        # Handle "noon" and "midnight"
        if 'noon' in time_str.lower():
            return '12:00 PM'
        if 'midnight' in time_str.lower():
            return '12:00 AM'
        
        # Handle quarter/half patterns
        if 'quarter past' in time_str.lower():
            hour = re.search(r'quarter past (\d{1,2})', time_str.lower())
            if hour:
                return f"{hour.group(1)}:15"
        
        if 'half past' in time_str.lower():
            hour = re.search(r'half past (\d{1,2})', time_str.lower())
            if hour:
                return f"{hour.group(1)}:30"
        
        # Handle quarter to
        if 'quarter to' in time_str.lower():
            hour = re.search(r'quarter to (\d{1,2})', time_str.lower())
            if hour:
                h = int(hour.group(1))
                if h == 1:
                    return '12:45'
                else:
                    return f"{h-1}:45"
        
        return time_str
    
    def extract_with_separate_calls(self, church_name: str, website_content: str) -> Dict:
        """Extract each service type separately for maximum accuracy"""
        print(f"🔍 Using separate extraction calls for: {church_name}")
        
        schedule = {}
        
        # Extract Mass times
        mass_schedule = self.extract_service_type(church_name, website_content, 'mass')
        schedule.update(mass_schedule)
        
        # Extract Confession times
        confession_schedule = self.extract_service_type(church_name, website_content, 'confession')
        schedule.update(confession_schedule)
        
        # Extract Adoration times
        adoration_schedule = self.extract_service_type(church_name, website_content, 'adoration')
        schedule.update(adoration_schedule)
        
        return schedule
    
    def extract_service_type(self, church_name: str, website_content: str, service_type: str) -> Dict:
        """Extract a specific service type"""
        
        service_info = {
            'mass': {
                'name': 'Mass',
                'keywords': ['mass', 'eucharist', 'liturgy', 'celebration', 'service'],
                'description': 'the main worship service with Eucharist'
            },
            'confession': {
                'name': 'Confession',
                'keywords': ['confession', 'reconciliation', 'penance'],
                'description': 'the sacrament of reconciliation'
            },
            'adoration': {
                'name': 'Adoration',
                'keywords': ['adoration', 'exposition', 'benediction', 'holy hour'],
                'description': 'prayer before the exposed Eucharist'
            }
        }
        
        info = service_info[service_type]
        
        prompt = f"""
        Extract ONLY {info['name']} times from this Catholic parish website.
        
        PARISH: {church_name}
        SERVICE TYPE: {info['name']} ({info['description']})
        
        Look specifically for these keywords: {', '.join(info['keywords'])}
        
        WEBSITE CONTENT:
        {website_content[:4000]}...
        
        Return ONLY a JSON object with this structure:
        {{
            "{service_type}_sunday": ["time1", "time2"],
            "{service_type}_monday": ["time1"],
            "{service_type}_tuesday": ["time1"],
            "{service_type}_wednesday": ["time1"],
            "{service_type}_thursday": ["time1"],
            "{service_type}_friday": ["time1"],
            "{service_type}_saturday": ["time1"]
        }}
        
        If no {info['name']} times found for a day, use empty array [].
        Return only the JSON, no additional text.
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800,
                temperature=0.1
            )
            
            schedule_text = response.choices[0].message.content.strip()
            schedule_data = json.loads(schedule_text)
            
            return schedule_data
            
        except Exception as e:
            print(f"   ❌ Error extracting {service_type}: {e}")
            return {}

def main():
    """Test the improved extractor"""
    extractor = ImprovedScheduleExtractor()
    
    # Test with sample content
    test_content = """
    Mass Schedule:
    Sunday: 8:00 AM, 10:30 AM, 5:00 PM
    Monday-Friday: 8:00 AM
    Saturday: 5:00 PM (Vigil Mass)
    
    Confession Times:
    Saturday: 3:30 PM - 4:30 PM
    Tuesday: 6:00 PM - 7:00 PM
    
    Adoration:
    Perpetual Adoration Chapel
    First Friday: 9:00 AM - 5:00 PM
    """
    
    result = extractor.extract_schedule_comprehensive("Test Church", test_content)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main() 