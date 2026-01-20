import requests
from bs4 import BeautifulSoup
import time
import json
from typing import List, Dict, Optional
import random
import logging
from content_filter import filter_slang_terms

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Constants
HTML_PARSER = 'html.parser'

class SlangScraper:
    def __init__(self, enable_filtering: bool = True):
        self.base_url = "https://www.urbandictionary.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
        self.slang_terms = []
        self.filtered_terms = []  # Terms that didn't pass PG-13 filter
        self.enable_filtering = enable_filtering
        self.session = requests.Session()

    def get_random_page(self) -> str:
        """Get a random page from Urban Dictionary with retry logic"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.session.get(f"{self.base_url}/random.php", headers=self.headers, timeout=10)
                response.raise_for_status()
                return response.text
            except requests.exceptions.RequestException as e:
                logging.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(random.uniform(5, 10))  # Longer delay between retries
                else:
                    raise

    def _extract_term_from_div(self, term_div) -> Optional[Dict]:
        """Extract a single term from a definition div"""
        try:
            word_elem = term_div.find('a', class_='word')
            meaning_elem = term_div.find('div', class_='meaning')
            example_elem = term_div.find('div', class_='example')
            author_elem = term_div.find('a', class_='author')
            contributor_elem = term_div.find('div', class_='contributor')

            term = {
                'word': word_elem.text.strip() if word_elem else '',
                'definition': meaning_elem.text.strip() if meaning_elem else '',
                'example': example_elem.text.strip() if example_elem else '',
                'author': author_elem.text.strip() if author_elem else '',
                'date': contributor_elem.text.strip() if contributor_elem else ''
            }

            if term['word'] and term['definition']:
                logging.info(f"Successfully extracted term: {term['word']}")
                return term
            return None
        except Exception as e:
            logging.error(f"Error extracting term: {str(e)}")
            return None
    
    def extract_slang_terms(self, html_content: str) -> List[Dict]:
        """Extract slang terms and their definitions from the page"""
        soup = BeautifulSoup(html_content, HTML_PARSER)
        terms = []
        
        # Updated selectors based on current Urban Dictionary structure
        for term_div in soup.find_all('div', class_='definition'):
            term = self._extract_term_from_div(term_div)
            if term:
                terms.append(term)
        
        return terms

    def save_to_json(self, filename: str = 'slang_terms.json', rejected_filename: str = None):
        """Save the collected slang terms to a JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.slang_terms, f, ensure_ascii=False, indent=4)
            logging.info(f"Successfully saved {len(self.slang_terms)} approved terms to {filename}")
            
            # Optionally save rejected terms for review
            if self.filtered_terms and rejected_filename:
                with open(rejected_filename, 'w', encoding='utf-8') as f:
                    json.dump(self.filtered_terms, f, ensure_ascii=False, indent=4)
                logging.info(f"Saved {len(self.filtered_terms)} filtered terms to {rejected_filename}")
        except Exception as e:
            logging.error(f"Error saving to file: {str(e)}")

    def scrape(self, num_pages: int = 10):
        """Main scraping function with improved error handling and PG-13 filtering"""
        raw_terms = []
        
        for i in range(num_pages):
            try:
                logging.info(f"Scraping page {i+1}/{num_pages}")
                html_content = self.get_random_page()
                terms = self.extract_slang_terms(html_content)
                raw_terms.extend(terms)
                
                # Longer, random delay between requests
                delay = random.uniform(5, 15)
                logging.info(f"Waiting {delay:.2f} seconds before next request...")
                time.sleep(delay)
                
            except Exception as e:
                logging.error(f"Error occurred while scraping page {i+1}: {str(e)}")
                continue

        logging.info(f"Scraping completed. Total raw terms collected: {len(raw_terms)}")
        
        # Apply PG-13 filtering if enabled
        if self.enable_filtering and raw_terms:
            logging.info("Applying PG-13 content filtering...")
            approved, rejected = filter_slang_terms(raw_terms)
            self.slang_terms = approved
            self.filtered_terms = rejected
            logging.info(f"Filtering complete: {len(approved)} approved, {len(rejected)} filtered out")
        else:
            self.slang_terms = raw_terms
        
        self.save_to_json()

if __name__ == "__main__":
    try:
        scraper = SlangScraper()
        scraper.scrape(num_pages=10)  # Adjust the number of pages as needed
    except KeyboardInterrupt:
        logging.info("Scraping interrupted by user. Saving collected data...")
        scraper.save_to_json()
    except Exception as e:
        logging.error(f"Fatal error: {str(e)}") 