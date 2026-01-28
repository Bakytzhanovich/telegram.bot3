"""
Script to add more vocabulary words to the database
"""
import sqlite3
import json

def add_words():
    """Add comprehensive vocabulary to database"""
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    
    # Extended vocabulary list
    words = [
        # A1 Level - Beginner
        {
            "word": "hello",
            "transcription": "/həˈloʊ/",
            "part_of_speech": "interjection",
            "cefr_level": "A1",
            "category": "general",
            "translations": json.dumps({"ru": "привет"}),
            "examples": json.dumps([
                {"en": "Hello, how are you?", "ru": "Привет, как дела?"},
                {"en": "Say hello to your friend.", "ru": "Поздоровайся с другом."}
            ]),
            "synonyms": json.dumps(["hi", "greetings"]),
            "antonyms": json.dumps(["goodbye"])
        },
        {
            "word": "book",
            "transcription": "/bʊk/",
            "part_of_speech": "noun",
            "cefr_level": "A1",
            "category": "general",
            "translations": json.dumps({"ru": "книга"}),
            "examples": json.dumps([
                {"en": "I'm reading a good book.", "ru": "Я читаю хорошую книгу."},
                {"en": "This book is interesting.", "ru": "Эта книга интересная."}
            ]),
            "synonyms": json.dumps(["novel", "volume"]),
            "antonyms": json.dumps([])
        },
        {
            "word": "water",
            "transcription": "/ˈwɔːtər/",
            "part_of_speech": "noun",
            "cefr_level": "A1",
            "category": "general",
            "translations": json.dumps({"ru": "вода"}),
            "examples": json.dumps([
                {"en": "I need a glass of water.", "ru": "Мне нужен стакан воды."},
                {"en": "Water is essential for life.", "ru": "Вода необходима для жизни."}
            ]),
            "synonyms": json.dumps(["H2O", "liquid"]),
            "antonyms": json.dumps([])
        },
        {
            "word": "friend",
            "transcription": "/frend/",
            "part_of_speech": "noun",
            "cefr_level": "A1",
            "category": "general",
            "translations": json.dumps({"ru": "друг"}),
            "examples": json.dumps([
                {"en": "She is my best friend.", "ru": "Она мой лучший друг."},
                {"en": "We've been friends for years.", "ru": "Мы дружим много лет."}
            ]),
            "synonyms": json.dumps(["companion", "buddy", "pal"]),
            "antonyms": json.dumps(["enemy", "foe"])
        },
        {
            "word": "house",
            "transcription": "/haʊs/",
            "part_of_speech": "noun",
            "cefr_level": "A1",
            "category": "general",
            "translations": json.dumps({"ru": "дом"}),
            "examples": json.dumps([
                {"en": "I live in a big house.", "ru": "Я живу в большом доме."},
                {"en": "This house has three bedrooms.", "ru": "В этом доме три спальни."}
            ]),
            "synonyms": json.dumps(["home", "residence", "dwelling"]),
            "antonyms": json.dumps([])
        },
        
        # A2 Level - Elementary
        {
            "word": "beautiful",
            "transcription": "/ˈbjuːtɪfəl/",
            "part_of_speech": "adjective",
            "cefr_level": "A2",
            "category": "general",
            "translations": json.dumps({"ru": "красивый"}),
            "examples": json.dumps([
                {"en": "She has a beautiful smile.", "ru": "У неё красивая улыбка."},
                {"en": "What a beautiful day!", "ru": "Какой прекрасный день!"}
            ]),
            "synonyms": json.dumps(["pretty", "lovely", "attractive"]),
            "antonyms": json.dumps(["ugly", "unattractive"])
        },
        {
            "word": "important",
            "transcription": "/ɪmˈpɔːrtənt/",
            "part_of_speech": "adjective",
            "cefr_level": "A2",
            "category": "general",
            "translations": json.dumps({"ru": "важный"}),
            "examples": json.dumps([
                {"en": "This is very important.", "ru": "Это очень важно."},
                {"en": "Education is important for success.", "ru": "Образование важно для успеха."}
            ]),
            "synonyms": json.dumps(["significant", "crucial", "vital"]),
            "antonyms": json.dumps(["unimportant", "trivial"])
        },
        {
            "word": "understand",
            "transcription": "/ˌʌndərˈstænd/",
            "part_of_speech": "verb",
            "cefr_level": "A2",
            "category": "general",
            "translations": json.dumps({"ru": "понимать"}),
            "examples": json.dumps([
                {"en": "I understand what you mean.", "ru": "Я понимаю, что вы имеете в виду."},
                {"en": "Do you understand English?", "ru": "Вы понимаете английский?"}
            ]),
            "synonyms": json.dumps(["comprehend", "grasp", "get"]),
            "antonyms": json.dumps(["misunderstand", "confuse"])
        },
        
        # B1 Level - Intermediate
        {
            "word": "achieve",
            "transcription": "/əˈtʃiːv/",
            "part_of_speech": "verb",
            "cefr_level": "B1",
            "category": "general",
            "translations": json.dumps({"ru": "достигать, добиваться"}),
            "examples": json.dumps([
                {"en": "She wants to achieve her goals.", "ru": "Она хочет достичь своих целей."},
                {"en": "We can achieve success through hard work.", "ru": "Мы можем добиться успеха упорным трудом."}
            ]),
            "synonyms": json.dumps(["accomplish", "attain", "reach"]),
            "antonyms": json.dumps(["fail", "lose"])
        },
        {
            "word": "opportunity",
            "transcription": "/ˌɑːpərˈtuːnəti/",
            "part_of_speech": "noun",
            "cefr_level": "B1",
            "category": "business",
            "translations": json.dumps({"ru": "возможность, шанс"}),
            "examples": json.dumps([
                {"en": "This is a great opportunity for you.", "ru": "Это отличная возможность для вас."},
                {"en": "Don't miss this opportunity.", "ru": "Не упустите эту возможность."}
            ]),
            "synonyms": json.dumps(["chance", "possibility", "prospect"]),
            "antonyms": json.dumps([])
        },
        {
            "word": "develop",
            "transcription": "/dɪˈveləp/",
            "part_of_speech": "verb",
            "cefr_level": "B1",
            "category": "business",
            "translations": json.dumps({"ru": "развивать, разрабатывать"}),
            "examples": json.dumps([
                {"en": "We need to develop new skills.", "ru": "Нам нужно развивать новые навыки."},
                {"en": "The company is developing a new product.", "ru": "Компания разрабатывает новый продукт."}
            ]),
            "synonyms": json.dumps(["create", "build", "establish"]),
            "antonyms": json.dumps(["destroy", "demolish"])
        },
        
        # B2 Level - Upper-Intermediate
        {
            "word": "significant",
            "transcription": "/sɪɡˈnɪfɪkənt/",
            "part_of_speech": "adjective",
            "cefr_level": "B2",
            "category": "general",
            "translations": json.dumps({"ru": "значительный, важный"}),
            "examples": json.dumps([
                {"en": "This is a significant improvement.", "ru": "Это значительное улучшение."},
                {"en": "The results are statistically significant.", "ru": "Результаты статистически значимы."}
            ]),
            "synonyms": json.dumps(["important", "notable", "substantial"]),
            "antonyms": json.dumps(["insignificant", "minor"])
        },
        {
            "word": "efficient",
            "transcription": "/ɪˈfɪʃənt/",
            "part_of_speech": "adjective",
            "cefr_level": "B2",
            "category": "business",
            "translations": json.dumps({"ru": "эффективный, производительный"}),
            "examples": json.dumps([
                {"en": "We need a more efficient system.", "ru": "Нам нужна более эффективная система."},
                {"en": "She is very efficient at her job.", "ru": "Она очень эффективна в своей работе."}
            ]),
            "synonyms": json.dumps(["productive", "effective", "competent"]),
            "antonyms": json.dumps(["inefficient", "ineffective"])
        },
        
        # C1 Level - Advanced
        {
            "word": "sophisticated",
            "transcription": "/səˈfɪstɪkeɪtɪd/",
            "part_of_speech": "adjective",
            "cefr_level": "C1",
            "category": "general",
            "translations": json.dumps({"ru": "сложный, изощренный, утонченный"}),
            "examples": json.dumps([
                {"en": "This is a sophisticated system.", "ru": "Это сложная система."},
                {"en": "She has sophisticated taste.", "ru": "У неё утончённый вкус."}
            ]),
            "synonyms": json.dumps(["complex", "advanced", "refined"]),
            "antonyms": json.dumps(["simple", "basic", "crude"])
        },
        {
            "word": "comprehensive",
            "transcription": "/ˌkɑːmprɪˈhensɪv/",
            "part_of_speech": "adjective",
            "cefr_level": "C1",
            "category": "academic",
            "translations": json.dumps({"ru": "всесторонний, полный"}),
            "examples": json.dumps([
                {"en": "We need a comprehensive analysis.", "ru": "Нам нужен всесторонний анализ."},
                {"en": "This is a comprehensive guide.", "ru": "Это полное руководство."}
            ]),
            "synonyms": json.dumps(["complete", "thorough", "extensive"]),
            "antonyms": json.dumps(["incomplete", "partial"])
        },
        
        # IT Category
        {
            "word": "algorithm",
            "transcription": "/ˈælɡərɪðəm/",
            "part_of_speech": "noun",
            "cefr_level": "B2",
            "category": "it",
            "translations": json.dumps({"ru": "алгоритм"}),
            "examples": json.dumps([
                {"en": "This algorithm is very efficient.", "ru": "Этот алгоритм очень эффективен."},
                {"en": "We need to optimize the algorithm.", "ru": "Нам нужно оптимизировать алгоритм."}
            ]),
            "synonyms": json.dumps(["procedure", "method", "process"]),
            "antonyms": json.dumps([])
        },
        {
            "word": "database",
            "transcription": "/ˈdeɪtəbeɪs/",
            "part_of_speech": "noun",
            "cefr_level": "B1",
            "category": "it",
            "translations": json.dumps({"ru": "база данных"}),
            "examples": json.dumps([
                {"en": "We store all information in a database.", "ru": "Мы храним всю информацию в базе данных."},
                {"en": "The database needs to be updated.", "ru": "Базу данных нужно обновить."}
            ]),
            "synonyms": json.dumps(["repository", "data store"]),
            "antonyms": json.dumps([])
        },
        
        # Travel Category
        {
            "word": "destination",
            "transcription": "/ˌdestɪˈneɪʃən/",
            "part_of_speech": "noun",
            "cefr_level": "B1",
            "category": "travel",
            "translations": json.dumps({"ru": "место назначения, пункт назначения"}),
            "examples": json.dumps([
                {"en": "Paris is our final destination.", "ru": "Париж - наш конечный пункт назначения."},
                {"en": "What's your travel destination?", "ru": "Какое у вас место назначения?"}
            ]),
            "synonyms": json.dumps(["location", "place", "endpoint"]),
            "antonyms": json.dumps([])
        },
        {
            "word": "accommodation",
            "transcription": "/əˌkɑːməˈdeɪʃən/",
            "part_of_speech": "noun",
            "cefr_level": "B2",
            "category": "travel",
            "translations": json.dumps({"ru": "жилье, размещение"}),
            "examples": json.dumps([
                {"en": "We booked accommodation in advance.", "ru": "Мы забронировали жильё заранее."},
                {"en": "The accommodation was comfortable.", "ru": "Жильё было комфортным."}
            ]),
            "synonyms": json.dumps(["lodging", "housing", "residence"]),
            "antonyms": json.dumps([])
        }
    ]
    
    # Insert words (skip if already exists)
    added_count = 0
    for word_data in words:
        try:
            c.execute('''INSERT INTO vocabulary 
                         (word, transcription, part_of_speech, cefr_level, category, translations, examples, synonyms, antonyms)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (word_data["word"], word_data["transcription"], word_data["part_of_speech"],
                      word_data["cefr_level"], word_data["category"], word_data["translations"],
                      word_data["examples"], word_data["synonyms"], word_data["antonyms"]))
            added_count += 1
        except sqlite3.IntegrityError:
            # Word already exists, skip
            continue
    
    conn.commit()
    conn.close()
    
    print(f"✅ Добавлено {added_count} новых слов в базу данных!")
    print(f"Всего слов в базе: {added_count + 4}")  # 4 уже было

if __name__ == "__main__":
    add_words()





