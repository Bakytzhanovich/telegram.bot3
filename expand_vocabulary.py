"""
Script to expand vocabulary database with 1000+ words
Optimized for fast insertion
"""
import sqlite3
import json
from generate_1000_words import generate_words

def expand_vocabulary():
    """Add 1000+ words to database with optimizations"""
    conn = sqlite3.connect('english_bot.db')
    # Enable WAL mode and optimizations
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA cache_size = -64000")
    conn.execute("PRAGMA temp_store = MEMORY")
    
    c = conn.cursor()
    
    # Get words from generator
    words_data = generate_words()
    
    # Insert words in batch (skip if already exists)
    added_count = 0
    skipped_count = 0
    
    # Use executemany for better performance
    for word_data in words_data:
        try:
            # Prepare data
            word = word_data["word"]
            transcription = word_data.get("transcription", "")
            part_of_speech = word_data.get("part_of_speech", "")
            cefr_level = word_data.get("cefr_level", "A1")
            category = word_data.get("category", "general")
            
            # Handle translations
            if isinstance(word_data.get("translations"), dict):
                translations = json.dumps(word_data["translations"])
            else:
                translations = json.dumps({"ru": word_data.get("translation_ru", "")})
            
            # Handle examples
            examples_list = []
            if word_data.get("example_en") and word_data.get("example_ru"):
                examples_list.append({
                    "en": word_data["example_en"],
                    "ru": word_data["example_ru"]
                })
            examples = json.dumps(examples_list)
            
            # Handle synonyms and antonyms
            synonyms = json.dumps(word_data.get("synonyms", []))
            antonyms = json.dumps(word_data.get("antonyms", []))
            
            c.execute('''INSERT INTO vocabulary 
                         (word, transcription, part_of_speech, cefr_level, category, translations, examples, synonyms, antonyms)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (word, transcription, part_of_speech, cefr_level, category, translations, examples, synonyms, antonyms))
            added_count += 1
        except sqlite3.IntegrityError:
            # Word already exists, skip
            skipped_count += 1
            continue
        except Exception as e:
            print(f"Error adding word {word_data.get('word', 'unknown')}: {e}")
            skipped_count += 1
            continue
    
    conn.commit()
    
    # Count total words by level
    c.execute("SELECT cefr_level, COUNT(*) FROM vocabulary GROUP BY cefr_level ORDER BY cefr_level")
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
        pass
    
    print("=" * 70)
    print("✅ РАСШИРЕНИЕ СЛОВАРЯ ЗАВЕРШЕНО")
    print("=" * 70)
    print(f"✅ Добавлено новых слов: {added_count}")
    print(f"⏭️  Пропущено (уже есть): {skipped_count}")
    print(f"📊 Всего слов в базе: {total_words}")
    print()
    print("📈 Распределение по уровням:")
    for level in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']:
        count = level_counts.get(level, 0)
        print(f"  {level}: {count} слов")
    print("=" * 70)

if __name__ == "__main__":
    expand_vocabulary()


