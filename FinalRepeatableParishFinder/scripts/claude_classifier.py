#!/usr/bin/env python3
"""
Claude-powered Catholic Church Classifier
Uses Claude to determine if a church is Catholic based on its name and context
"""

import os
import time
import anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ClaudeCatholicClassifier:
    def __init__(self):
        """Initialize the Claude classifier"""
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        
        self.client = anthropic.Anthropic(api_key=api_key)
        
        # Cache for results to avoid repeated API calls
        self.cache = {}
        
    def is_catholic_church(self, church_name, church_address=None, church_website=None):
        """
        Use Claude to determine if a church is Catholic
        
        Args:
            church_name (str): Name of the church
            church_address (str, optional): Address of the church
            church_website (str, optional): Website of the church
            
        Returns:
            bool: True if Catholic, False otherwise
        """
        
        # Create cache key
        cache_key = f"{church_name.lower()}_{church_address.lower() if church_address else 'no_address'}"
        
        # Check cache first
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Prepare context for Claude
        context_parts = [f"Church Name: {church_name}"]
        if church_address:
            context_parts.append(f"Address: {church_address}")
        if church_website:
            context_parts.append(f"Website: {church_website}")
        
        context = "\n".join(context_parts)
        
        # Create prompt for Claude
        prompt = f"""You are an expert on religious denominations and church identification. Your task is to determine if a church is Catholic (Roman Catholic) based on its name and any available information.

IMPORTANT GUIDELINES:
1. Catholic churches are part of the Roman Catholic Church, under the authority of the Pope
2. Look for Catholic naming patterns, saints, and terminology
3. Be aware that some Protestant churches may use similar names
4. Consider the context and location when available
5. IMPORTANT: "Church of the [Catholic term]" names are typically Catholic:
   - Church of the Incarnation (refers to Jesus becoming human)
   - Church of the Epiphany (refers to the revelation of Jesus to the Magi)
   - Church of the Assumption (refers to Mary's assumption into heaven)
   - Church of the Nativity (refers to Jesus' birth)
   - Church of the Resurrection (refers to Jesus' resurrection)
   - Church of the Holy Spirit (refers to the Holy Spirit)
   - Church of the Sacred Heart (refers to Jesus' sacred heart)
   - Church of the Immaculate Conception (refers to Mary's immaculate conception)

CHURCH INFORMATION:
{context}

Based on this information, is this church Catholic (Roman Catholic)?

Respond with ONLY "YES" or "NO" followed by a brief explanation.

Examples:
- "St. Thomas Aquinas Church" → YES (St. Thomas Aquinas is a Catholic saint)
- "First Baptist Church" → NO (Baptist denomination)
- "St. John's Lutheran Church" → NO (Lutheran denomination)
- "Our Lady of Lourdes Catholic Church" → YES (Our Lady is Catholic terminology)
- "Church of the Incarnation" → YES (Incarnation refers to Jesus becoming human, Catholic doctrine)
- "Church of the Epiphany" → YES (Epiphany refers to the revelation of Jesus to the Magi, Catholic feast)
- "Grace Community Church" → NO (Generic Protestant name)

Your response:"""

        try:
            # Call Claude
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=100,
                temperature=0.1,  # Low temperature for consistent results
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # Parse response
            response_text = response.content[0].text.strip().lower()
            
            # Extract decision
            is_catholic = response_text.startswith('yes')
            
            # Cache the result
            self.cache[cache_key] = is_catholic
            
            # Rate limiting
            time.sleep(0.5)
            
            return is_catholic
            
        except Exception as e:
            print(f"❌ Claude classification error: {e}")
            # Fallback to rule-based method
            return self._fallback_rule_based(church_name)
    
    def _fallback_rule_based(self, church_name):
        """Fallback rule-based method if Claude fails"""
        name_lower = church_name.lower()
        
        # Strong Catholic indicators
        strong_catholic = [
            "catholic", "cathedral", "basilica", "shrine", "our lady",
            "sacred heart", "immaculate", "assumption", "annunciation",
            "visitation", "nativity", "ascension", "resurrection",
            "holy trinity", "holy family", "holy cross", "holy name",
            "holy rosary", "holy spirit", "holy angels", "holy redeemer"
        ]
        
        # Catholic church naming patterns
        catholic_church_patterns = [
            "church of the incarnation", "church of the epiphany", 
            "church of the assumption", "church of the nativity",
            "church of the resurrection", "church of the holy spirit",
            "church of the sacred heart", "church of the immaculate conception",
            "church of the blessed sacrament", "church of the good shepherd",
            "church of the holy family", "church of the holy cross",
            "church of the holy name", "church of the holy rosary"
        ]
        
        # Non-Catholic indicators
        non_catholic = [
            "baptist", "methodist", "lutheran", "presbyterian", "episcopal",
            "anglican", "orthodox", "mormon", "jehovah", "seventh day",
            "christian science", "unitarian", "quaker", "mennonite",
            "assembly of god", "pentecostal", "nazarene", "church of christ",
            "church of god", "salvation army", "evangelical", "fundamentalist",
            "reformed", "calvinist", "congregational", "disciples of christ",
            "free will baptist", "southern baptist", "american baptist",
            "united methodist", "african methodist", "christian methodist",
            "united church of christ", "church of the brethren", "brethren",
            "amish", "hutterite", "moravian", "wesleyan", "nazarene",
            "free methodist", "evangelical free", "grace", "gospel",
            "community church", "non-denominational", "interdenominational"
        ]
        
        # Check non-Catholic first
        for indicator in non_catholic:
            if indicator in name_lower:
                return False
        
        # Check Catholic church patterns
        for pattern in catholic_church_patterns:
            if pattern in name_lower:
                return True
        
        # Check Catholic indicators
        for indicator in strong_catholic:
            if indicator in name_lower:
                return True
        
        # Check for common Catholic saints
        if ("st." in name_lower or "saint" in name_lower) and "church" in name_lower:
            common_catholic_saints = [
                "thomas aquinas", "francis", "mary", "joseph", "peter", "paul",
                "john", "michael", "patrick", "andrew", "james", "luke", "mark",
                "matthew", "stephen", "anthony", "vincent", "dominic", "augustine",
                "monica", "elizabeth", "anne", "cecilia", "agnes", "rose", "clare",
                "teresa", "bernadette", "margaret", "catherine", "dorothy", "helen",
                "joan", "julia", "lucy", "martha", "philomena", "rita", "theresa"
            ]
            
            for saint in common_catholic_saints:
                if saint in name_lower:
                    return True
        
        return False
    
    def batch_classify(self, churches, batch_size=10):
        """
        Classify multiple churches in batches
        
        Args:
            churches (list): List of church dictionaries
            batch_size (int): Number of churches to process at once
            
        Returns:
            list: List of (church, is_catholic) tuples
        """
        results = []
        
        for i in range(0, len(churches), batch_size):
            batch = churches[i:i + batch_size]
            print(f"🔍 Classifying batch {i//batch_size + 1}/{(len(churches) + batch_size - 1)//batch_size}")
            
            for church in batch:
                is_catholic = self.is_catholic_church(
                    church.get('name', ''),
                    church.get('address', ''),
                    church.get('website', '')
                )
                results.append((church, is_catholic))
                
                # Show progress
                status = "✅" if is_catholic else "❌"
                print(f"   {status} {church.get('name', 'Unknown')}")
        
        return results

def test_classifier():
    """Test the Claude classifier with known examples"""
    
    print("🧪 TESTING CLAUDE CATHOLIC CLASSIFIER")
    print("=" * 50)
    
    classifier = ClaudeCatholicClassifier()
    
    test_churches = [
        {"name": "St Thomas Aquinas Church", "address": "401 Alderman Rd, Charlottesville, VA"},
        {"name": "Holy Comforter Catholic Church", "address": "208 E Jefferson St, Charlottesville, VA"},
        {"name": "Church of the Incarnation", "address": "1465 Incarnation Dr, Charlottesville, VA"},
        {"name": "First Baptist Church", "address": "123 Main St, Charlottesville, VA"},
        {"name": "St. John's Lutheran Church", "address": "456 Oak Ave, Charlottesville, VA"},
        {"name": "Our Lady of Lourdes Catholic Church", "address": "789 Pine St, Charlottesville, VA"},
        {"name": "Grace Community Church", "address": "321 Elm St, Charlottesville, VA"},
        {"name": "St. Mary's Catholic Church", "address": "654 Maple Dr, Charlottesville, VA"}
    ]
    
    for church in test_churches:
        is_catholic = classifier.is_catholic_church(
            church['name'], 
            church['address']
        )
        status = "✅ CATHOLIC" if is_catholic else "❌ NOT CATHOLIC"
        print(f"{status}: {church['name']}")

if __name__ == "__main__":
    test_classifier() 