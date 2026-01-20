"""
PG-13 Content Filter for Slang Terms
Filters explicit content while allowing mild language and educational context
"""

import re
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class PG13ContentFilter:
    """Moderate PG-13 content filtering system"""
    
    def __init__(self):
        # Extreme profanity - always filter
        self.extreme_profanity = [
            r'\b(fuck|f\*\*\*|f\*ck|f\*\*k)\b',
            r'\b(sh\*t|shit|sh\*\*)\b',
            r'\b(damn|d\*\*n)\b',  # Mild, allow in context
            r'\b(bitch|b\*\*ch|b\*\*\*h)\b',
            r'\b(ass|a\*\*|a\*\*\*)\b',  # Context-dependent
            r'\b(nigga|n\*\*\*a|n\*\*\*\*)\b',
            r'\b(nigger|n\*\*\*er)\b',
        ]
        
        # Explicit sexual content
        self.sexual_content = [
            r'\b(sex|sexual|intercourse)\b',  # Too broad, context-dependent
            r'\b(porn|pornography|xxx)\b',
            r'\b(masturbat|masturb\*\*tion)\b',
            r'\b(orgasm|climax)\b',
            r'\b(p\*\*\*|penis|d\*\*\*)\b',
            r'\b(v\*\*\*|vagina|p\*\*\*y)\b',
            r'\b(f\*\*\*ing|f\*\*king)\b',
            r'\b(blow job|b\*\*w j\*\*b)\b',
        ]
        
        # Violence and hate speech
        self.violence_hate = [
            r'\b(kill|murder|suicide)\b',  # Context-dependent
            r'\b(hate|racist|racism)\b',  # Context-dependent
            r'\b(violence|violent|assault)\b',
            r'\b(weapon|gun|knife|stab)\b',  # Context-dependent
        ]
        
        # Allowed in context (educational/mild)
        self.context_allowed = [
            r'\b(damn|darn)\b',  # Mild expletives
            r'\b(hell|heck)\b',
            r'\b(crap|crud)\b',
        ]
        
        # Build compiled regex patterns
        self.extreme_patterns = [re.compile(pattern, re.IGNORECASE) 
                                for pattern in self.extreme_profanity + self.sexual_content]
        self.violence_patterns = [re.compile(pattern, re.IGNORECASE) 
                                 for pattern in self.violence_hate]
        
    def check_extreme_content(self, text: str) -> bool:
        """Check if text contains extreme content that should be filtered"""
        text_lower = text.lower()
        
        # Check for extreme profanity and sexual content
        for pattern in self.extreme_patterns:
            if pattern.search(text):
                # Check if it's in an educational context
                if not self._is_educational_context(text):
                    return True
        
        # Check for violence/hate in non-educational context
        for pattern in self.violence_patterns:
            if pattern.search(text) and not self._is_educational_context(text):
                # Allow if it's just describing slang definition, not promoting violence
                if not self._is_promotional_violence(text):
                    continue
                return True
        
        return False
    
    def _is_educational_context(self, text: str) -> bool:
        """Determine if content is in educational context"""
        educational_indicators = [
            'slang term', 'definition', 'meaning', 'refers to', 
            'commonly used', 'urban dictionary', 'means',
            'also known as', 'abbreviation for', 'short for'
        ]
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in educational_indicators)
    
    def _is_promotional_violence(self, text: str) -> bool:
        """Check if text promotes violence rather than just describes it"""
        promotional_words = ['punch', 'attack', 'beat up', 'harm', 'hurt']
        text_lower = text.lower()
        return any(word in text_lower for word in promotional_words)
    
    def filter_term(self, term: Dict) -> Tuple[bool, str]:
        """
        Filter a slang term. Returns (is_allowed, reason)
        
        Args:
            term: Dictionary with 'word', 'definition', 'example' keys
            
        Returns:
            Tuple of (is_allowed: bool, reason: str)
        """
        # Check word itself (some words might be inherently inappropriate)
        if term.get('word'):
            word_lower = term['word'].lower()
            # Filter racial slurs regardless of context
            if any(slur in word_lower for slur in ['nigger', 'nigga', 'n****']):
                return False, "Contains racial slur"
        
        # Check definition
        definition = term.get('definition', '')
        if definition:
            if self.check_extreme_content(definition):
                return False, "Definition contains extreme content"
        
        # Check example
        example = term.get('example', '')
        if example:
            if self.check_extreme_content(example):
                # Examples can be more lenient if it's song lyrics context
                if 'song' not in example.lower() and 'lyric' not in example.lower():
                    if self.check_extreme_content(example):
                        return False, "Example contains extreme content"
        
        return True, "Passed filtering"
    
    def categorize_term(self, term: Dict) -> str:
        """Categorize slang term based on content"""
        definition = term.get('definition', '').lower()
        word = term.get('word', '').lower()
        
        # Hip-hop specific categories
        if any(word in definition for word in ['rap', 'hip hop', 'hip-hop', 'rapper', 'mc']):
            return 'hip-hop'
        
        # Money/wealth related
        if any(word in definition for word in ['money', 'rich', 'wealth', 'cash', 'dollar', 'expensive']):
            return 'money'
        
        # Clothing/style
        if any(word in definition for word in ['clothes', 'fashion', 'style', 'wear', 'outfit', 'drip']):
            return 'style'
        
        # Drugs (filtered but categorized)
        if any(word in definition for word in ['drug', 'weed', 'marijuana', 'high', 'stoned']):
            return 'drugs'
        
        # Relationships
        if any(word in definition for word in ['girl', 'boy', 'dating', 'relationship', 'love', 'crush']):
            return 'relationships'
        
        # General/other
        return 'general'


def filter_slang_terms(terms: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """
    Filter a list of slang terms into approved and rejected lists
    
    Args:
        terms: List of slang term dictionaries
        
    Returns:
        Tuple of (approved_terms, rejected_terms)
    """
    filter_instance = PG13ContentFilter()
    approved = []
    rejected = []
    
    for term in terms:
        is_allowed, reason = filter_instance.filter_term(term)
        if is_allowed:
            # Add category to approved terms
            category = filter_instance.categorize_term(term)
            term['category'] = category
            approved.append(term)
        else:
            term['rejection_reason'] = reason
            rejected.append(term)
            logger.debug(f"Filtered term '{term.get('word')}': {reason}")
    
    return approved, rejected
