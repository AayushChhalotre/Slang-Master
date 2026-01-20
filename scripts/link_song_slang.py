"""
Script to link slang terms found in song lyrics to songs in database
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def find_slang_in_lyrics(lyrics: str, db: Database) -> list:
    """Find slang terms from database that appear in lyrics"""
    if not lyrics:
        return []
    
    # Get all slang terms from database
    cursor = db.conn.cursor()
    cursor.execute('SELECT id, word FROM slang_terms WHERE is_pg13_approved = 1')
    slang_terms = cursor.fetchall()
    
    found_terms = []
    lyrics_lower = lyrics.lower()
    
    for term in slang_terms:
        term_id, word = term
        # Check if word appears in lyrics (word boundary match)
        pattern = r'\b' + re.escape(word.lower()) + r'\b'
        if re.search(pattern, lyrics_lower):
            # Find line number and excerpt
            lines = lyrics.split('\n')
            for line_num, line in enumerate(lines, 1):
                if re.search(pattern, line.lower()):
                    found_terms.append({
                        'term_id': term_id,
                        'word': word,
                        'line_number': line_num,
                        'lyric_excerpt': line.strip()[:100]  # First 100 chars
                    })
                    break  # Only link once per song
    
    return found_terms


def link_all_songs(db: Database):
    """Link all songs to slang terms found in their lyrics"""
    cursor = db.conn.cursor()
    cursor.execute('SELECT id, title, lyrics FROM songs WHERE lyrics IS NOT NULL')
    songs = cursor.fetchall()
    
    linked_count = 0
    total_links = 0
    
    for song in songs:
        song_id, title, lyrics = song
        logger.info(f"Processing: {title}")
        
        found_terms = find_slang_in_lyrics(lyrics, db)
        
        for term_info in found_terms:
            db.link_song_slang(
                song_id,
                term_info['term_id'],
                term_info.get('line_number'),
                term_info.get('lyric_excerpt'),
                'auto-detected from lyrics'
            )
            total_links += 1
        
        if found_terms:
            linked_count += 1
            logger.info(f"  Linked {len(found_terms)} slang terms")
    
    logger.info(f"\nSummary:")
    logger.info(f"  Songs processed: {len(songs)}")
    logger.info(f"  Songs with slang: {linked_count}")
    logger.info(f"  Total links created: {total_links}")


def main():
    db = Database()
    logger.info("Linking slang terms to songs...")
    link_all_songs(db)
    db.close()


if __name__ == "__main__":
    main()
