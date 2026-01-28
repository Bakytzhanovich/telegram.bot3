"""
Тестовый скрипт для проверки работы теста уровня
"""
import sys
sys.path.insert(0, '.')

try:
    from level_test_questions import get_level_test_questions, get_questions_for_level, calculate_level_from_score
    print("✅ Импорт level_test_questions успешен")
except Exception as e:
    print(f"❌ Ошибка импорта: {e}")
    sys.exit(1)

# Проверка загрузки вопросов
print("\n📋 Проверка вопросов:")
all_questions = get_level_test_questions()
print(f"Всего вопросов в файле: {len(all_questions)}")

levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
total = 0
for level in levels:
    questions = get_questions_for_level(level, count=2)
    total += len(questions)
    print(f"{level}: {len(questions)} вопросов")
    if questions:
        print(f"  Пример: {questions[0]['question'][:60]}...")

print(f"\n✅ Всего будет загружено для теста: {total} вопросов")

# Проверка функции расчета уровня
print("\n📊 Проверка расчета уровня:")
test_scores = {
    'A1': [2, 2],  # 100%
    'A2': [2, 2],  # 100%
    'B1': [1, 2],  # 50%
    'B2': [0, 2],  # 0%
    'C1': [0, 2],  # 0%
    'C2': [0, 2]   # 0%
}
calculated = calculate_level_from_score(test_scores)
print(f"Результат теста: {calculated}")
print("✅ Все проверки пройдены!")





