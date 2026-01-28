"""
Просмотр слов, разделенных по уровням CEFR
"""
import sqlite3
import json

def view_words_by_level():
    """Показать все слова, разделенные по уровням"""
    conn = sqlite3.connect('english_bot.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # Получить все слова, отсортированные по уровню
    c.execute('''SELECT * FROM vocabulary 
                 ORDER BY 
                   CASE cefr_level 
                     WHEN 'A1' THEN 1 
                     WHEN 'A2' THEN 2 
                     WHEN 'B1' THEN 3 
                     WHEN 'B2' THEN 4 
                     WHEN 'C1' THEN 5 
                     WHEN 'C2' THEN 6 
                   END, word''')
    
    words = c.fetchall()
    conn.close()
    
    # Группировка по уровням
    levels = {
        'A1': {'name': 'Beginner (Начальный)', 'words': []},
        'A2': {'name': 'Elementary (Элементарный)', 'words': []},
        'B1': {'name': 'Intermediate (Средний)', 'words': []},
        'B2': {'name': 'Upper-Intermediate (Выше среднего)', 'words': []},
        'C1': {'name': 'Advanced (Продвинутый)', 'words': []},
        'C2': {'name': 'Proficiency (Профессиональный)', 'words': []}
    }
    
    for row in words:
        word = dict(row)
        level = word['cefr_level']
        translations = json.loads(word.get('translations', '{}'))
        ru_translation = translations.get('ru', 'нет перевода')
        
        word_info = {
            'id': word['id'],
            'word': word['word'],
            'transcription': word.get('transcription', ''),
            'translation': ru_translation,
            'category': word.get('category', 'general'),
            'part_of_speech': word.get('part_of_speech', '')
        }
        
        if level in levels:
            levels[level]['words'].append(word_info)
    
    # Вывод результатов
    print("=" * 80)
    print("СЛОВАРЬ ПО УРОВНЯМ CEFR")
    print("=" * 80)
    print()
    
    total_words = 0
    for level_code in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']:
        level_data = levels[level_code]
        words_list = level_data['words']
        
        if words_list:
            print(f"\n{'='*80}")
            print(f"📊 {level_code} - {level_data['name']}")
            print(f"   Всего слов: {len(words_list)}")
            print(f"{'='*80}")
            
            for word_info in words_list:
                print(f"\n  {word_info['word']} {word_info['transcription']}")
                print(f"    🇷🇺 Перевод: {word_info['translation']}")
                print(f"    📂 Категория: {word_info['category'].capitalize()}")
                print(f"    🔤 Часть речи: {word_info['part_of_speech'].capitalize()}")
            
            total_words += len(words_list)
    
    print(f"\n{'='*80}")
    print(f"📚 ВСЕГО СЛОВ В БАЗЕ: {total_words}")
    print(f"{'='*80}")
    
    # Статистика по категориям
    print("\n📈 СТАТИСТИКА ПО КАТЕГОРИЯМ:")
    print("-" * 80)
    
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    c.execute('''SELECT category, COUNT(*) as count 
                 FROM vocabulary 
                 GROUP BY category 
                 ORDER BY count DESC''')
    
    for row in c.fetchall():
        category, count = row
        print(f"  {category.capitalize():20} : {count} слов")
    
    conn.close()
    
    # Статистика по уровням
    print("\n📊 СТАТИСТИКА ПО УРОВНЯМ:")
    print("-" * 80)
    
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    c.execute('''SELECT cefr_level, COUNT(*) as count 
                 FROM vocabulary 
                 GROUP BY cefr_level 
                 ORDER BY 
                   CASE cefr_level 
                     WHEN 'A1' THEN 1 
                     WHEN 'A2' THEN 2 
                     WHEN 'B1' THEN 3 
                     WHEN 'B2' THEN 4 
                     WHEN 'C1' THEN 5 
                     WHEN 'C2' THEN 6 
                   END''')
    
    for row in c.fetchall():
        level, count = row
        level_name = levels[level]['name']
        print(f"  {level:3} ({level_name.split('(')[0].strip():20}) : {count} слов")
    
    conn.close()

if __name__ == "__main__":
    view_words_by_level()





