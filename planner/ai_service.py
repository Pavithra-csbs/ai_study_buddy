"""
AI Service — integrates OpenAI for timetable and quiz generation.
Falls back to rule-based logic if no API key is configured.
"""
import os
import json
import random
from datetime import date, timedelta, datetime
from django.conf import settings

try:
    from openai import OpenAI
    _client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
except Exception:
    _client = None


# ─────────────────────────────────────────────
# MOTIVATIONAL QUOTES BANK
# ─────────────────────────────────────────────
MOTIVATIONAL_QUOTES = [
    {"quote": "The secret of getting ahead is getting started.", "author": "Mark Twain"},
    {"quote": "It always seems impossible until it's done.", "author": "Nelson Mandela"},
    {"quote": "Don't watch the clock; do what it does. Keep going.", "author": "Sam Levenson"},
    {"quote": "Success is the sum of small efforts repeated day in and day out.", "author": "Robert Collier"},
    {"quote": "Believe you can and you're halfway there.", "author": "Theodore Roosevelt"},
    {"quote": "Education is the most powerful weapon you can use to change the world.", "author": "Nelson Mandela"},
    {"quote": "The harder you work for something, the greater you'll feel when you achieve it.", "author": "Unknown"},
    {"quote": "Push yourself, because no one else is going to do it for you.", "author": "Unknown"},
    {"quote": "Great things never come from comfort zones.", "author": "Unknown"},
    {"quote": "Dream it. Wish it. Do it.", "author": "Unknown"},
    {"quote": "Stay focused and never give up.", "author": "Unknown"},
    {"quote": "Your only limit is your mind.", "author": "Unknown"},
    {"quote": "Little by little, a little becomes a lot.", "author": "Tanzanian Proverb"},
    {"quote": "Study hard, for the well is deep and our brains are shallow.", "author": "Richard Baxter"},
    {"quote": "The beautiful thing about learning is nobody can take it away from you.", "author": "B.B. King"},
]


def get_daily_quote():
    """Returns a deterministically selected quote for today."""
    day_index = date.today().toordinal() % len(MOTIVATIONAL_QUOTES)
    return MOTIVATIONAL_QUOTES[day_index]


# ─────────────────────────────────────────────
# TIMETABLE GENERATION
# ─────────────────────────────────────────────
def generate_timetable_ai(student, subjects):
    """
    Uses OpenAI to generate a study timetable.
    Falls back to rule-based generation if API is unavailable.
    """
    if _client and settings.OPENAI_API_KEY:
        return _generate_timetable_openai(student, subjects)
    return _generate_timetable_rule_based(student, subjects)


def _generate_timetable_openai(student, subjects):
    """OpenAI-powered timetable generation."""
    subject_info = []
    for s in subjects:
        days_left = s.days_until_exam() or 30
        subject_info.append({
            "name": s.name,
            "days_until_exam": days_left,
            "priority": s.get_priority_display(),
            "difficulty": s.difficulty,
        })

    prompt = f"""
You are an expert study planner for a student.
Student: {student.get_full_name() or student.username}, Semester {student.semester}
Subjects: {json.dumps(subject_info, indent=2)}

Generate a 7-day study timetable as a JSON array of objects.
Each object must have:
  - "day": date string (YYYY-MM-DD) starting from today
  - "subject": subject name from the list
  - "topic": a realistic study topic for that subject
  - "duration_hours": float (0.5 to 3.0)
  - "start_time": "HH:MM" in 24h format

Prioritize subjects with nearest exam dates and highest difficulty.
Return ONLY the JSON array, no explanation.
"""
    try:
        response = _client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.7,
        )
        content = response.choices[0].message.content.strip()
        # Extract JSON if wrapped in code blocks
        if '```' in content:
            content = content.split('```')[1]
            if content.startswith('json'):
                content = content[4:]
        return json.loads(content)
    except Exception as e:
        print(f"OpenAI timetable error: {e}")
        return _generate_timetable_rule_based(None, subjects)


def _generate_timetable_rule_based(student, subjects):
    """Rule-based fallback timetable generation."""
    sessions = []
    today = date.today()
    start_times = ["09:00", "11:00", "14:00", "16:00", "19:00"]

    # Sort subjects by exam date and priority
    sorted_subjects = sorted(
        subjects,
        key=lambda s: (s.days_until_exam() or 999, {'H': 0, 'M': 1, 'L': 2}.get(s.priority, 1))
    )

    if not sorted_subjects:
        return sessions

    for day_offset in range(7):
        current_date = today + timedelta(days=day_offset)
        # Assign 2 subjects per day
        day_subjects = sorted_subjects[day_offset % len(sorted_subjects):] + sorted_subjects[:day_offset % len(sorted_subjects)]
        day_subjects = day_subjects[:2]

        for i, subject in enumerate(day_subjects):
            topics = [f"Chapter {day_offset + 1} - Core Concepts",
                      f"Practice Problems", f"Revision & Notes",
                      f"Formula Review", f"Mock Test Prep"]
            sessions.append({
                "day": current_date.strftime('%Y-%m-%d'),
                "subject": subject.name,
                "topic": topics[day_offset % len(topics)],
                "duration_hours": 1.5 + (subject.difficulty * 0.1),
                "start_time": start_times[i % len(start_times)],
            })
    return sessions


# ─────────────────────────────────────────────
# QUIZ GENERATION
# ─────────────────────────────────────────────
def generate_quiz_ai(subject_name, topic, num_questions=5, difficulty='medium'):
    """Generate MCQ quiz using OpenAI or rule-based fallback."""
    if _client and settings.OPENAI_API_KEY:
        return _generate_quiz_openai(subject_name, topic, num_questions, difficulty)
    return _generate_quiz_rule_based(subject_name, topic, num_questions)


def _generate_quiz_openai(subject_name, topic, num_questions, difficulty):
    """OpenAI-powered quiz generation."""
    prompt = f"""
Generate {num_questions} multiple-choice questions about "{topic}" in the subject "{subject_name}".
Difficulty level: {difficulty}.

Return a JSON array. Each item must have:
  - "question": the question text
  - "options": array of exactly 4 options (strings)
  - "correct_index": integer 0–3 (index of the correct option in "options")
  - "explanation": brief explanation of the correct answer

Return ONLY the JSON array, nothing else.
"""
    try:
        response = _client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.8,
        )
        content = response.choices[0].message.content.strip()
        if '```' in content:
            content = content.split('```')[1]
            if content.startswith('json'):
                content = content[4:]
        return json.loads(content)
    except Exception as e:
        print(f"OpenAI quiz error: {e}")
        return _generate_quiz_rule_based(subject_name, topic, num_questions)


def _generate_quiz_rule_based(subject_name, topic, num_questions):
    """Rule-based fallback quiz questions (generic but functional)."""
    templates = [
        {
            "question": f"Which of the following best describes a key concept in {topic}?",
            "options": [
                f"The fundamental principle of {topic}",
                f"An unrelated concept from {subject_name}",
                f"A common misconception about {topic}",
                f"None of the above"
            ],
            "correct_index": 0,
            "explanation": f"The fundamental principle is the core of {topic}."
        },
        {
            "question": f"What is the primary goal when studying {topic} in {subject_name}?",
            "options": [
                "Memorising definitions only",
                "Understanding underlying concepts and applying them",
                "Skipping practice problems",
                "Reading once without notes"
            ],
            "correct_index": 1,
            "explanation": "Understanding and application leads to deep learning."
        },
        {
            "question": f"Which study technique is most effective for mastering {topic}?",
            "options": [
                "Passive reading",
                "Active recall and spaced repetition",
                "Highlighting without review",
                "Only watching videos"
            ],
            "correct_index": 1,
            "explanation": "Active recall with spaced repetition is scientifically proven to be the most effective."
        },
        {
            "question": f"In {subject_name}, {topic} is best understood by:",
            "options": [
                "Skipping fundamentals",
                "Connecting it to real-world examples",
                "Avoiding practice",
                "Memorising without understanding"
            ],
            "correct_index": 1,
            "explanation": "Real-world connections make concepts stick."
        },
        {
            "question": f"How often should a student review {topic} for best retention?",
            "options": [
                "Once a semester",
                "Only before exams",
                "Regularly using spaced intervals",
                "Never — once is enough"
            ],
            "correct_index": 2,
            "explanation": "Spaced repetition dramatically improves long-term retention."
        },
    ]
    return templates[:num_questions]
