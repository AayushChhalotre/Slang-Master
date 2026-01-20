"""
Script to populate database with scraped slang terms and songs
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from content_filter import filter_slang_terms
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_slang_from_json(filename: str = 'slang_terms.json'):
    """Load slang terms from JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            terms = json.load(f)
        logger.info(f"Loaded {len(terms)} slang terms from {filename}")
        return terms
    except FileNotFoundError:
        logger.warning(f"File {filename} not found")
        return []
    except Exception as e:
        logger.error(f"Error loading slang terms: {e}")
        return []


def load_songs_from_json(filename: str = 'genius_songs.json'):
    """Load songs from JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            songs = json.load(f)
        logger.info(f"Loaded {len(songs)} songs from {filename}")
        return songs
    except FileNotFoundError:
        logger.warning(f"File {filename} not found")
        return []
    except Exception as e:
        logger.error(f"Error loading songs: {e}")
        return []


def populate_slang_terms(db: Database, terms: list):
    """Populate database with slang terms"""
    logger.info("Filtering and inserting slang terms...")
    approved, rejected = filter_slang_terms(terms)
    
    logger.info(f"Approved: {len(approved)}, Rejected: {len(rejected)}")
    
    inserted = 0
    for term in approved:
        term_id = db.insert_slang_term(term)
        if term_id:
            inserted += 1
    
    logger.info(f"Successfully inserted {inserted} slang terms")
    return inserted


def populate_songs(db: Database, songs: list):
    """Populate database with songs"""
    logger.info("Inserting songs...")
    
    inserted = 0
    for song in songs:
        song_id = db.insert_song(song)
        if song_id:
            inserted += 1
            
            # Link slang terms to songs if available
            if song.get('slang_terms'):
                for slang_word in song['slang_terms']:
                    slang_term = db.get_slang_by_word(slang_word)
                    if slang_term:
                        db.link_song_slang(song_id, slang_term['id'])
    
    logger.info(f"Successfully inserted {inserted} songs")
    return inserted


def main():
    db = Database()
    
    # Load and populate slang terms
    slang_terms = load_slang_from_json('slang_terms.json')
    if slang_terms:
        populate_slang_terms(db, slang_terms)
    
    # Load and populate songs
    songs = load_songs_from_json('genius_songs.json')
    if songs:
        populate_songs(db, songs)
    
    logger.info("Database population complete!")
    db.close()


if __name__ == "__main__":
    main()
