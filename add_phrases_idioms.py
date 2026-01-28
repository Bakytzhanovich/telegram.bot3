"""
Script to add sample phrases and idioms to the database
"""
import sqlite3
import json
from db_schema import init_database

def add_phrases_and_idioms():
    """Add sample phrases and idioms to database"""
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    
    # Sample phrases
    phrases = [
        {
            "phrase": "How are you?",
            "translation": "Как дела?",
            "explanation": "Стандартное приветствие, используется для вежливого интереса к состоянию собеседника",
            "examples": json.dumps([
                {"en": "How are you today?", "ru": "Как дела сегодня?"},
                {"en": "I'm fine, how are you?", "ru": "У меня все хорошо, а у тебя?"}
            ]),
            "cefr_level": "A1",
            "category": "general"
        },
        {
            "phrase": "What's up?",
            "translation": "Что нового? / Как дела?",
            "explanation": "Неформальное приветствие, используется между друзьями",
            "examples": json.dumps([
                {"en": "Hey, what's up?", "ru": "Привет, что нового?"},
                {"en": "Not much, what's up with you?", "ru": "Ничего особенного, а у тебя?"}
            ]),
            "cefr_level": "A1",
            "category": "general"
        },
        {
            "phrase": "I'm looking forward to",
            "translation": "Я с нетерпением жду",
            "explanation": "Выражение ожидания чего-то приятного",
            "examples": json.dumps([
                {"en": "I'm looking forward to seeing you.", "ru": "Я с нетерпением жду встречи с тобой."},
                {"en": "We're looking forward to the weekend.", "ru": "Мы с нетерпением ждем выходных."}
            ]),
            "cefr_level": "B1",
            "category": "general"
        },
        {
            "phrase": "Let me know",
            "translation": "Дай мне знать / Сообщи мне",
            "explanation": "Просьба сообщить информацию",
            "examples": json.dumps([
                {"en": "Let me know when you're ready.", "ru": "Дай мне знать, когда будешь готов."},
                {"en": "Please let me know if you need help.", "ru": "Пожалуйста, сообщи мне, если нужна помощь."}
            ]),
            "cefr_level": "B1",
            "category": "general"
        },
        {
            "phrase": "It's up to you",
            "translation": "Решать тебе / Как скажешь",
            "explanation": "Выражение, что решение зависит от собеседника",
            "examples": json.dumps([
                {"en": "Where should we go? It's up to you.", "ru": "Куда пойдем? Решать тебе."},
                {"en": "What do you want to eat? It's up to you.", "ru": "Что хочешь поесть? Как скажешь."}
            ]),
            "cefr_level": "B1",
            "category": "general"
        },
        {
            "phrase": "I couldn't agree more",
            "translation": "Полностью согласен",
            "explanation": "Выражение полного согласия",
            "examples": json.dumps([
                {"en": "This is a great idea. I couldn't agree more.", "ru": "Это отличная идея. Полностью согласен."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "phrase": "That makes sense",
            "translation": "Это имеет смысл / Логично",
            "explanation": "Выражение понимания и согласия с логикой",
            "examples": json.dumps([
                {"en": "We should start early. That makes sense.", "ru": "Нам стоит начать рано. Это логично."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "phrase": "I'm afraid",
            "translation": "Боюсь, что / К сожалению",
            "explanation": "Вежливое выражение сожаления или беспокойства",
            "examples": json.dumps([
                {"en": "I'm afraid I can't help you.", "ru": "Боюсь, я не могу вам помочь."},
                {"en": "I'm afraid we're out of stock.", "ru": "К сожалению, у нас нет в наличии."}
            ]),
            "cefr_level": "B2",
            "category": "business"
        },
        {
            "phrase": "To be honest",
            "translation": "Честно говоря",
            "explanation": "Вводная фраза для выражения честного мнения",
            "examples": json.dumps([
                {"en": "To be honest, I don't like this idea.", "ru": "Честно говоря, мне не нравится эта идея."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "phrase": "As far as I'm concerned",
            "translation": "Что касается меня / На мой взгляд",
            "explanation": "Выражение личного мнения",
            "examples": json.dumps([
                {"en": "As far as I'm concerned, this is the best solution.", "ru": "На мой взгляд, это лучшее решение."}
            ]),
            "cefr_level": "C1",
            "category": "general"
        }
    ]
    
    # Sample idioms
    idioms = [
        {
            "idiom": "Break the ice",
            "translation": "Разбить лед / Начать разговор",
            "meaning": "Начать разговор в неловкой ситуации",
            "examples": json.dumps([
                {"en": "He told a joke to break the ice.", "ru": "Он рассказал шутку, чтобы разбить лед."},
                {"en": "Let's play a game to break the ice.", "ru": "Давайте поиграем в игру, чтобы начать общение."}
            ]),
            "cefr_level": "B1",
            "category": "general"
        },
        {
            "idiom": "Piece of cake",
            "translation": "Проще простого",
            "meaning": "Что-то очень легкое",
            "examples": json.dumps([
                {"en": "The exam was a piece of cake.", "ru": "Экзамен был проще простого."},
                {"en": "Don't worry, it's a piece of cake.", "ru": "Не волнуйся, это проще простого."}
            ]),
            "cefr_level": "B1",
            "category": "general"
        },
        {
            "idiom": "Hit the nail on the head",
            "translation": "Попасть в точку",
            "meaning": "Точно определить проблему или решение",
            "examples": json.dumps([
                {"en": "You hit the nail on the head with that comment.", "ru": "Ты попал в точку с этим комментарием."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "idiom": "Once in a blue moon",
            "translation": "Очень редко",
            "meaning": "Что-то происходит крайне редко",
            "examples": json.dumps([
                {"en": "I only see him once in a blue moon.", "ru": "Я вижу его очень редко."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "idiom": "The ball is in your court",
            "translation": "Решение за тобой",
            "meaning": "Теперь твоя очередь принимать решение",
            "examples": json.dumps([
                {"en": "I've made my offer. The ball is in your court now.", "ru": "Я сделал предложение. Теперь решение за тобой."}
            ]),
            "cefr_level": "B2",
            "category": "business"
        },
        {
            "idiom": "Bite the bullet",
            "translation": "Стиснуть зубы / Принять трудное решение",
            "meaning": "Решиться на что-то трудное или неприятное",
            "examples": json.dumps([
                {"en": "I need to bite the bullet and tell him the truth.", "ru": "Мне нужно стиснуть зубы и сказать ему правду."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "idiom": "Cost an arm and a leg",
            "translation": "Стоить целое состояние",
            "meaning": "Быть очень дорогим",
            "examples": json.dumps([
                {"en": "This car costs an arm and a leg.", "ru": "Эта машина стоит целое состояние."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "idiom": "Let the cat out of the bag",
            "translation": "Выдать секрет",
            "meaning": "Случайно раскрыть секрет",
            "examples": json.dumps([
                {"en": "She let the cat out of the bag about the surprise party.", "ru": "Она случайно выдала секрет о вечеринке-сюрпризе."}
            ]),
            "cefr_level": "B2",
            "category": "general"
        },
        {
            "idiom": "Under the weather",
            "translation": "Нездоровиться",
            "meaning": "Чувствовать себя плохо, болеть",
            "examples": json.dumps([
                {"en": "I'm feeling a bit under the weather today.", "ru": "Сегодня мне немного нездоровится."}
            ]),
            "cefr_level": "B1",
            "category": "general"
        },
        {
            "idiom": "A blessing in disguise",
            "translation": "Скрытое благословение",
            "meaning": "Что-то плохое, что в итоге оказалось хорошим",
            "examples": json.dumps([
                {"en": "Losing that job was a blessing in disguise.", "ru": "Потеря той работы оказалась скрытым благословением."}
            ]),
            "cefr_level": "C1",
            "category": "general"
        }
    ]
    
    # Insert phrases
    for phrase_data in phrases:
        try:
            c.execute('''INSERT OR IGNORE INTO phrases 
                         (phrase, translation, explanation, examples, cefr_level, category)
                         VALUES (?, ?, ?, ?, ?, ?)''',
                     (phrase_data['phrase'], phrase_data['translation'], 
                      phrase_data.get('explanation', ''),
                      phrase_data.get('examples', '[]'),
                      phrase_data['cefr_level'], phrase_data['category']))
        except Exception as e:
            print(f"Error inserting phrase {phrase_data['phrase']}: {e}")
    
    # Insert idioms
    for idiom_data in idioms:
        try:
            c.execute('''INSERT OR IGNORE INTO idioms 
                         (idiom, translation, meaning, examples, cefr_level, category)
                         VALUES (?, ?, ?, ?, ?, ?)''',
                     (idiom_data['idiom'], idiom_data['translation'],
                      idiom_data.get('meaning', ''),
                      idiom_data.get('examples', '[]'),
                      idiom_data['cefr_level'], idiom_data['category']))
        except Exception as e:
            print(f"Error inserting idiom {idiom_data['idiom']}: {e}")
    
    conn.commit()
    conn.close()
    
    print(f"✅ Added {len(phrases)} phrases and {len(idioms)} idioms to database")

if __name__ == "__main__":
    init_database()
    add_phrases_and_idioms()





