"""
Script to add comprehensive vocabulary to database
Adds large word list organized by CEFR levels
"""
import sqlite3
import json
from comprehensive_vocabulary import get_comprehensive_vocabulary

def add_comprehensive_words():
    """Add comprehensive vocabulary to database"""
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    
    # Get comprehensive vocabulary
    words = get_comprehensive_vocabulary()
    
    # Insert words (skip if already exists)
    added_count = 0
    skipped_count = 0
    
    for word_data in words:
        try:
            c.execute('''INSERT INTO vocabulary 
                         (word, transcription, part_of_speech, cefr_level, category, translations, examples, synonyms, antonyms)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (word_data["word"], word_data.get("transcription", ""), word_data.get("part_of_speech", ""),
                      word_data["cefr_level"], word_data.get("category", "general"), word_data.get("translations", "{}"),
                      word_data.get("examples", "[]"), word_data.get("synonyms", "[]"), word_data.get("antonyms", "[]")))
            added_count += 1
        except sqlite3.IntegrityError:
            # Word already exists, skip
            skipped_count += 1
            continue
    
    conn.commit()
    
    # Count total words by level
    c.execute("SELECT cefr_level, COUNT(*) FROM vocabulary GROUP BY cefr_level")
    level_counts = dict(c.fetchall())
    
    # Count total words
    c.execute("SELECT COUNT(*) FROM vocabulary")
    total_words = c.fetchone()[0]
    
    conn.close()
    
    # Clear vocabulary cache if DatabaseOperations instance exists
    try:
        from db_operations import DatabaseOperations
        db = DatabaseOperations('english_bot.db')
        db.clear_vocabulary_cache()
    except:
        pass  # If cache doesn't exist, it's okay
    
    print(f"✅ Добавлено {added_count} новых слов в базу данных!")
    print(f"⏭️  Пропущено {skipped_count} слов (уже существуют)")
    print(f"\n📊 Статистика по уровням:")
    for level in ["A1", "A2", "B1", "B2", "C1", "C2"]:
        count = level_counts.get(level, 0)
        print(f"   {level}: {count} слов")
    print(f"\n📚 Всего слов в базе: {total_words}")

if __name__ == "__main__":
    add_comprehensive_words()

