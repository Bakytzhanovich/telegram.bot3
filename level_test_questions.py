"""
CEFR Level Test Questions
Questions for determining user's English level (A1-C2)
Optimized with caching
"""
import json
from functools import lru_cache

LEVEL_TEST_QUESTIONS = [
    # A1 Level Questions
    {
        "question": "What is the correct form? 'I ___ a student.'",
        "options": ["am", "is", "are", "be"],
        "correct": 0,
        "level": "A1",
        "explanation": "For 'I', we use 'am'"
    },
    {
        "question": "Choose the correct word: 'I have a red ___ .'",
        "options": ["apple", "apples", "an apple", "the apple"],
        "correct": 0,
        "level": "A1",
        "explanation": "After 'a', we use singular noun without article"
    },
    {
        "question": "What is the plural of 'book'?",
        "options": ["book", "books", "bookes", "bookies"],
        "correct": 1,
        "level": "A1",
        "explanation": "Regular plural: book → books"
    },
    {
        "question": "Choose the correct word: 'This is ___ book.'",
        "options": ["a", "an", "the", "no article"],
        "correct": 0,
        "level": "A1",
        "explanation": "Use 'a' before consonant sounds"
    },
    {
        "question": "What is 'hello' in Russian?",
        "options": ["пока", "привет", "спасибо", "пожалуйста"],
        "correct": 1,
        "level": "A1",
        "explanation": "Hello means привет in Russian"
    },
    
    # A2 Level Questions
    {
        "question": "Choose the correct form: 'She ___ to school every day.'",
        "options": ["go", "goes", "going", "went"],
        "correct": 1,
        "level": "A2",
        "explanation": "Third person singular present simple: goes"
    },
    {
        "question": "What does 'beautiful' mean?",
        "options": ["ugly", "pretty", "big", "small"],
        "correct": 1,
        "level": "A2",
        "explanation": "Beautiful means pretty or attractive"
    },
    {
        "question": "Choose the correct past tense: 'Yesterday I ___ a book.'",
        "options": ["read", "reads", "reading", "will read"],
        "correct": 0,
        "level": "A2",
        "explanation": "Past simple: read (same spelling, different pronunciation)"
    },
    {
        "question": "What does 'important' mean?",
        "options": ["unimportant", "significant", "small", "easy"],
        "correct": 1,
        "level": "A2",
        "explanation": "Important means significant or crucial"
    },
    {
        "question": "Choose the correct form: 'I ___ English every day.'",
        "options": ["study", "studies", "studying", "studied"],
        "correct": 0,
        "level": "A2",
        "explanation": "Present simple for habits: I study"
    },
    
    # B1 Level Questions
    {
        "question": "Choose the correct form: 'If I ___ rich, I would travel the world.'",
        "options": ["am", "was", "were", "be"],
        "correct": 2,
        "level": "B1",
        "explanation": "Second conditional: 'If I were' (subjunctive)"
    },
    {
        "question": "What does 'achieve' mean?",
        "options": ["fail", "succeed", "try", "want"],
        "correct": 1,
        "level": "B1",
        "explanation": "Achieve means to succeed in reaching a goal"
    },
    {
        "question": "Choose the correct form: 'I have ___ this book three times.'",
        "options": ["read", "reads", "reading", "readed"],
        "correct": 0,
        "level": "B1",
        "explanation": "Present perfect: have + past participle (read)"
    },
    {
        "question": "What does 'develop' mean?",
        "options": ["destroy", "create", "stop", "break"],
        "correct": 1,
        "level": "B1",
        "explanation": "Develop means to create or build something"
    },
    {
        "question": "Choose the correct form: 'She ___ to the party if she had time.'",
        "options": ["will go", "would go", "goes", "went"],
        "correct": 1,
        "level": "B1",
        "explanation": "Second conditional: would + base form"
    },
    
    # B2 Level Questions
    {
        "question": "Choose the correct word: 'The company needs a new ___ to increase sales.'",
        "options": ["strategic", "strategy", "strategically", "strategist"],
        "correct": 1,
        "level": "B2",
        "explanation": "Noun needed: 'strategy'"
    },
    {
        "question": "What does 'significant' mean?",
        "options": ["small", "important", "difficult", "easy"],
        "correct": 1,
        "level": "B2",
        "explanation": "Significant means important or notable"
    },
    {
        "question": "Choose the correct form: 'By next year, I ___ my degree.'",
        "options": ["will complete", "will have completed", "complete", "completed"],
        "correct": 1,
        "level": "B2",
        "explanation": "Future perfect: will have + past participle"
    },
    {
        "question": "What does 'efficient' mean?",
        "options": ["inefficient", "productive", "slow", "difficult"],
        "correct": 1,
        "level": "B2",
        "explanation": "Efficient means productive or effective"
    },
    {
        "question": "Choose the correct word: 'We need to ___ this problem carefully.'",
        "options": ["analyze", "analysis", "analytical", "analytically"],
        "correct": 0,
        "level": "B2",
        "explanation": "Verb needed: 'analyze'"
    },
    
    # C1 Level Questions
    {
        "question": "What does 'ubiquitous' mean?",
        "options": ["Rare", "Everywhere", "Temporary", "Complex"],
        "correct": 1,
        "level": "C1",
        "explanation": "Ubiquitous means present everywhere"
    },
    {
        "question": "Choose the correct form: 'Had I known about the meeting, I ___ attended.'",
        "options": ["would", "would have", "will", "had"],
        "correct": 1,
        "level": "C1",
        "explanation": "Third conditional: would have + past participle"
    },
    {
        "question": "What does 'sophisticated' mean?",
        "options": ["Simple", "Complex and refined", "Old", "New"],
        "correct": 1,
        "level": "C1",
        "explanation": "Sophisticated means complex, refined, or advanced"
    },
    {
        "question": "Choose the correct form: 'Not only ___ he speak English, but he also speaks French.'",
        "options": ["does", "do", "did", "will"],
        "correct": 0,
        "level": "C1",
        "explanation": "Inversion after 'not only': does he speak"
    },
    {
        "question": "What does 'comprehensive' mean?",
        "options": ["incomplete", "complete", "partial", "limited"],
        "correct": 1,
        "level": "C1",
        "explanation": "Comprehensive means complete or thorough"
    },
    
    # C2 Level Questions
    {
        "question": "What does 'serendipity' mean?",
        "options": ["Sadness", "Happy accident", "Anger", "Fear"],
        "correct": 1,
        "level": "C2",
        "explanation": "Serendipity means a fortunate discovery by accident"
    },
    {
        "question": "Choose the most appropriate word: 'The ___ nature of the problem requires careful analysis.'",
        "options": ["complex", "complicated", "intricate", "sophisticated"],
        "correct": 2,
        "level": "C2",
        "explanation": "Intricate suggests detailed complexity requiring careful analysis"
    },
    {
        "question": "What does 'ephemeral' mean?",
        "options": ["permanent", "temporary", "eternal", "lasting"],
        "correct": 1,
        "level": "C2",
        "explanation": "Ephemeral means lasting for a very short time"
    },
    {
        "question": "Choose the most appropriate word: 'Her ___ understanding of the subject impressed everyone.'",
        "options": ["superficial", "deep", "profound", "shallow"],
        "correct": 2,
        "level": "C2",
        "explanation": "Profound suggests deep and insightful understanding"
    },
    {
        "question": "What does 'meticulous' mean?",
        "options": ["careless", "careful", "hasty", "quick"],
        "correct": 1,
        "level": "C2",
        "explanation": "Meticulous means showing great attention to detail"
    }
]

# Cache questions by level for faster access
_questions_by_level_cache = None

def _get_questions_by_level():
    """Build and cache questions grouped by level"""
    global _questions_by_level_cache
    if _questions_by_level_cache is None:
        _questions_by_level_cache = {}
        for q in LEVEL_TEST_QUESTIONS:
            level = q.get('level', 'A1')
            if level not in _questions_by_level_cache:
                _questions_by_level_cache[level] = []
            _questions_by_level_cache[level].append(q)
    return _questions_by_level_cache

@lru_cache(maxsize=1)
def get_level_test_questions():
    """Get all level test questions (cached)"""
    return LEVEL_TEST_QUESTIONS

def get_questions_for_level(level: str, count: int = 3) -> list:
    """Get questions for specific level (optimized with cache)"""
    questions_by_level = _get_questions_by_level()
    level_questions = questions_by_level.get(level, [])
    return level_questions[:count]

def calculate_level_from_score(scores_by_level: dict) -> str:
    """
    Calculate user level based on test scores
    Returns CEFR level (A1-C2)
    """
    level_order = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
    
    # Calculate total score first
    total_correct = sum(scores[0] for scores in scores_by_level.values())
    total_questions = sum(scores[1] for scores in scores_by_level.values())
    overall_percentage = (total_correct / total_questions * 100) if total_questions > 0 else 0
    
    # If overall score is very low (<30%), return A1
    if overall_percentage < 30:
        return 'A1'
    
    # Find the highest level where user scored well (>=70%)
    for level in reversed(level_order):
        if level in scores_by_level:
            correct, total = scores_by_level[level]
            if total > 0 and (correct / total) >= 0.7:
                return level
    
    # If no level passed 70%, determine level based on overall performance
    # Find the highest level where user scored at least 50%
    for level in reversed(level_order):
        if level in scores_by_level:
            correct, total = scores_by_level[level]
            if total > 0 and (correct / total) >= 0.5:
                # If they scored 50%+, return one level below
                level_index = level_order.index(level)
                if level_index > 0:
                    return level_order[level_index - 1]
                return 'A1'
    
    # If overall score is low but they attempted higher levels, determine based on overall percentage
    if overall_percentage < 50:
        # Very low score - return A1 or A2 based on percentage
        if overall_percentage < 20:
            return 'A1'
        elif overall_percentage < 40:
            return 'A1'
        else:
            return 'A2'
    
    # If no level passed, find highest attempted and return one level below
    attempted_levels = [l for l in level_order if l in scores_by_level and scores_by_level[l][1] > 0]
    if attempted_levels:
        # Return one level below the highest attempted, but not lower than A1
        highest_attempted = attempted_levels[-1]
        highest_index = level_order.index(highest_attempted)
        if highest_index > 0:
            return level_order[highest_index - 1]
    
    return 'A1'

