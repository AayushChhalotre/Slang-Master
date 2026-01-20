"""
Genius.com scraper for lyrics, annotations, and trending songs
Scrapes lyrics with slang annotations and trending hip-hop charts
"""

import requests
from bs4 import BeautifulSoup
import time
import json
import re
from typing import List, Dict, Optional
import random
import logging
from urllib.parse import urljoin, quote

logger = logging.getLogger(__name__)

# Constants
HTML_PARSER = 'html.parser'


class GeniusScraper:
    """Scraper for Genius.com lyrics and annotations"""
    
    def __init__(self):
        self.base_url = "https://genius.com"
        self.api_base = "https://genius.com/api"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def search_song(self, query: str) -> List[Dict]:
        """Search for songs on Genius"""
        try:
            search_url = f"{self.base_url}/search"
            params = {'q': query}
            response = self.session.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, HTML_PARSER)
            results = []
            
            # Find song results in search page
            for item in soup.find_all('div', class_='mini_card', limit=10):
                try:
                    title_elem = item.find('a', class_='mini_card-title')
                    artist_elem = item.find('a', class_='mini_card-subtitle')
                    
                    if title_elem and artist_elem:
                        results.append({
                            'title': title_elem.text.strip(),
                            'artist': artist_elem.text.strip(),
                            'url': urljoin(self.base_url, title_elem.get('href', '')),
                            'type': 'song'
                        })
                except Exception as e:
                    logger.debug(f"Error parsing search result: {e}")
                    continue
            
            time.sleep(random.uniform(1, 3))  # Be respectful
            return results
            
        except Exception as e:
            logger.error(f"Error searching for '{query}': {e}")
            return []
    
    def get_song_lyrics(self, song_url: str) -> Optional[Dict]:
        """Get lyrics and annotations from a song page"""
        try:
            response = self.session.get(song_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, HTML_PARSER)
            
            # Extract song metadata
            title = soup.find('h1', class_='SongHeader__Title-sc-1b7aqpg-7')
            title_text = title.text.strip() if title else "Unknown"
            
            artist = soup.find('a', class_='SongHeader__Artist-sc-1b7aqpg-8')
            artist_text = artist.text.strip() if artist else "Unknown"
            
            # Extract lyrics
            lyrics_container = soup.find('div', {'data-lyrics-container': 'true'}) or \
                            soup.find('div', class_='Lyrics__Container-sc-1ynbvzw-1')
            
            lyrics_text = ""
            if lyrics_container:
                # Remove script and style elements
                for script in lyrics_container(["script", "style", "a"]):
                    script.decompose()
                lyrics_text = lyrics_container.get_text(separator='\n', strip=True)
            
            # Extract annotations (slang explanations)
            annotations = []
            annotation_divs = soup.find_all('div', class_='ReferentFragmentVariant')
            for ann in annotation_divs:
                try:
                    annotation_text = ann.get_text(strip=True)
                    # Find the slang term being annotated
                    referent = ann.find_parent('div', class_='Referent')
                    if referent:
                        slang_term_elem = referent.find('div', class_='ReferentFragment')
                        if slang_term_elem:
                            slang_term = slang_term_elem.get_text(strip=True)
                            annotations.append({
                                'slang_term': slang_term,
                                'explanation': annotation_text,
                                'context': 'lyrics'
                            })
                except Exception as e:
                    logger.debug(f"Error parsing annotation: {e}")
                    continue
            
            # Extract slang terms from lyrics (look for common patterns)
            slang_terms_in_lyrics = self._extract_slang_from_lyrics(lyrics_text)
            
            time.sleep(random.uniform(2, 4))  # Be respectful
            
            return {
                'title': title_text,
                'artist': artist_text,
                'url': song_url,
                'lyrics': lyrics_text,
                'annotations': annotations,
                'slang_terms': slang_terms_in_lyrics,
                'scraped_at': time.time()
            }
            
        except Exception as e:
            logger.error(f"Error getting lyrics from {song_url}: {e}")
            return None
    
    def _extract_slang_from_lyrics(self, lyrics: str) -> List[str]:
        """Extract potential slang terms from lyrics"""
        # This is a simple heuristic - can be enhanced
        slang_indicators = [
            r'\b(cap|drip|slaps|fire|lit|goat|bet|fr|frfr|deadass|lowkey|highkey)\b',
            r'\b(yeet|sus|simp|no cap|say less|periodt)\b',
        ]
        
        found_terms = []
        for pattern in slang_indicators:
            matches = re.findall(pattern, lyrics, re.IGNORECASE)
            found_terms.extend([m.lower() for m in matches])
        
        return list(set(found_terms))  # Remove duplicates
    
    def get_trending_hip_hop(self, limit: int = 20) -> List[Dict]:
        """Get trending hip-hop songs from Genius charts"""
        try:
            # Genius charts page
            charts_url = f"{self.base_url}/charts"
            response = self.session.get(charts_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, HTML_PARSER)
            trending_songs = []
            
            # Find chart entries
            chart_items = soup.find_all('div', class_='ChartSongdesktop__Container', limit=limit)
            
            for item in chart_items:
                try:
                    title_elem = item.find('div', class_='ChartSongdesktop__Title')
                    artist_elem = item.find('div', class_='ChartSongdesktop__Artist')
                    link_elem = item.find('a')
                    
                    if title_elem and artist_elem:
                        trending_songs.append({
                            'title': title_elem.text.strip(),
                            'artist': artist_elem.text.strip(),
                            'url': urljoin(self.base_url, link_elem.get('href', '')) if link_elem else None,
                            'position': len(trending_songs) + 1
                        })
                except Exception as e:
                    logger.debug(f"Error parsing chart item: {e}")
                    continue
            
            time.sleep(random.uniform(1, 2))
            return trending_songs
            
        except Exception as e:
            logger.error(f"Error getting trending songs: {e}")
            # Fallback: return empty list
            return []
    
    def get_hip_hop_charts(self) -> List[Dict]:
        """Get hip-hop specific charts"""
        try:
            # Try to get hip-hop genre charts
            hip_hop_url = f"{self.base_url}/charts/genres/hip-hop"
            response = self.session.get(hip_hop_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, HTML_PARSER)
            songs = []
            
            chart_items = soup.find_all('div', class_='ChartSongdesktop__Container', limit=50)
            
            for item in chart_items:
                try:
                    title_elem = item.find('div', class_='ChartSongdesktop__Title')
                    artist_elem = item.find('div', class_='ChartSongdesktop__Artist')
                    link_elem = item.find('a')
                    
                    if title_elem and artist_elem:
                        songs.append({
                            'title': title_elem.text.strip(),
                            'artist': artist_elem.text.strip(),
                            'url': urljoin(self.base_url, link_elem.get('href', '')) if link_elem else None,
                            'genre': 'hip-hop'
                        })
                except Exception as e:
                    logger.debug(f"Error parsing chart item: {e}")
                    continue
            
            time.sleep(random.uniform(1, 2))
            return songs
            
        except Exception as e:
            logger.warning(f"Error getting hip-hop charts, trying general charts: {e}")
            return self.get_trending_hip_hop(limit=50)
    
    def scrape_trending_songs(self, num_songs: int = 10) -> List[Dict]:
        """Scrape lyrics from trending hip-hop songs"""
        trending = self.get_hip_hop_charts()[:num_songs]
        song_data = []
        
        for song in trending:
            if song.get('url'):
                logger.info(f"Scraping lyrics for: {song['title']} by {song['artist']}")
                lyrics_data = self.get_song_lyrics(song['url'])
                if lyrics_data:
                    song_data.append(lyrics_data)
        
        return song_data
    
    def save_songs_to_json(self, songs: List[Dict], filename: str = 'genius_songs.json'):
        """Save scraped song data to JSON"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(songs, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(songs)} songs to {filename}")
        except Exception as e:
            logger.error(f"Error saving songs to file: {e}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = GeniusScraper()
    
    # Test: Get trending songs
    print("Fetching trending hip-hop songs...")
    trending = scraper.get_hip_hop_charts()
    print(f"Found {len(trending)} trending songs")
    
    # Test: Scrape a few songs
    if trending:
        print(f"\nScraping lyrics for top 3 songs...")
        songs_data = scraper.scrape_trending_songs(num_songs=3)
        scraper.save_songs_to_json(songs_data, 'test_genius_songs.json')
        print(f"Successfully scraped {len(songs_data)} songs")
