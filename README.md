# 🎓 StudyBuddy AI: Your Ultimate AI-Powered Study Companion

StudyBuddy AI is a premium, full-stack educational platform designed to help students optimize their learning through AI-driven planning, gamified motivation, and interactive assessment.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?style=flat&logo=django&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-412991?style=flat&logo=openai&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=flat&logo=bootstrap&logoColor=white)

---

## 🌟 Key Features

### 🚀 AI Study Timetable
Automatically generate personalized study schedules based on your subjects, exam dates, and available hours. The AI intelligently distributes topics to ensure maximum retention.

### 🧠 AI Quiz Hub
Test your knowledge with dynamic MCQ quizzes generated instantly by AI from any topic. Get detailed explanations and track your performance over time.

### 🏆 Gamified Leaderboard
Stay motivated by competing with fellow students. Earn points for every study session logged and quiz completed to climb the global ranks.

### 📊 Progress Analytics
Visualize your study habits with interactive Chart.js dashboards. Track hours studied per week, topic completion percentages, and subject mastery.

### 🎨 Premium UI/UX
Features a sleek, modern interface with:
- **Glassmorphism Design**: Soft, translucent elements for a premium feel.
- **Micro-animations**: Smooth transitions and hover effects for enhanced engagement.
- **Dynamic Charts**: Real-time visualization of your academic growth.

---

## �️ Tech Stack

- **Backend**: Python 3.11, Django 4.2.7, Django Rest Framework
- **Frontend**: HTML5, Vanilla JavaScript, CSS3 (Bootstrap 5 + Custom Modern Stylings)
- **AI Integration**: OpenAI API (GPT-4 / GPT-3.5)
- **Database**: SQLite (Development) / PostgreSQL (Production)
- **Data Visualization**: Chart.js
- **Form Handling**: Django-Crispy-Forms with Bootstrap 5
- **Assets**: Bootstrap Icons, Poppins & Inter Google Fonts

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.11+
- An OpenAI API Key

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/ai_study_buddy.git
cd ai_study_buddy

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory:
```env
DEBUG=True
SECRET_KEY=your_django_secret_key
OPENAI_API_KEY=your_openai_api_key
```

### 4. Database Setup
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run the Application
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000` to start your study journey!

---

## � Project Structure

- `users/`: Authentication, Student Profiles, and Global Scoring system.
- `planner/`: AI Timetable generation and Topic management.
- `quiz/`: AI Quiz generation engine and Results tracking.
- `dashboard/`: Core portal, Leaderboard, and Global Statistics.
- `templates/`: Centralized UI components and layout system.

---

Built with ❤️ by the StudyBuddy AI Team.
