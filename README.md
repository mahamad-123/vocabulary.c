# 🧠 Smart Vocabulary Trainer — AI Mentor + Agentic AI + Spaced Repetition

> **"Duolingo + AI Mentor + Anki + Personal AI Agent"** built for high-impact vocabulary learning, competitive exams, and job interviews.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](http://localhost:8501)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

---

## 🌟 Overview

**Smart Vocabulary Trainer** is a modern, responsive, portfolio-ready web application that acts as an **AI-powered personal English vocabulary coach**. It combines:
1. **6-Agent Autonomous Decision Engine** (*Observe → Analyze → Plan → Act → Measure → Adapt*).
2. **Interactive AI Mentor** with contextual memory of weak words and conversational study guidance.
3. **Phonetic, Telugu-Friendly & Multi-Style Mnemonic Generator** (*Funnier, Simpler, Telugu, Story*).
4. **SM-2 Spaced Repetition System with Python `heapq` Min-Heap** for $O(1)$ optimal scheduling.
5. **Dynamic AI Quiz & Flashcard Engine** targeting high-risk vocabulary.
6. **Matplotlib Visual Analytics & Ranked Weak Words Diagnostic**.

---

## 🏗️ System Architecture

```text
smart vocabulary/
│
├── app.py                      # Main Streamlit application & 12-page navigation router
│
├── core/
│   ├── __init__.py
│   ├── ai.py                   # OpenAI API integration & rich offline Demo Mode heuristics
│   ├── agent.py                # 6-Agent Orchestration & Decision Engine
│   ├── spaced_repetition.py    # SuperMemo-2 (SM-2) interval calculations & mastery states
│   ├── heap_manager.py         # Priority Queue with Min-Heap (heapq) for due words scheduling
│   ├── storage.py              # CSV persistence for vocabulary, review logs, quiz logs & settings
│   ├── analytics.py            # Matplotlib visual analytics & weak words computation
│   ├── auth.py                 # Multi-user authentication with salted SHA-256 password hashing
│   └── utils.py                # Custom CSS styling, badges, learning levels & export helpers
│
├── data/
│   ├── vocabulary.csv          # Vocabulary dataset (with Telugu tips, categories, mastery)
│   ├── review_history.csv      # SRS timestamped review logs
│   ├── user_settings.csv       # User onboarding goals, level, preferences
│   ├── quiz_history.csv        # Dynamic quiz scores and question histories
│   └── users.csv               # User credentials
│
├── requirements.txt            # Package dependencies
├── .env.example                # Sample environment config
├── run.bat                     # One-click Windows batch runner
├── run.ps1                     # PowerShell runner
├── test_core.py                # Unit & Integration test suite
└── README.md                   # Project documentation
```

---

## 🤖 The 6-Agent AI Architecture

Instead of merely answering questions, the system features an **Agentic AI learning loop**:

```text
                LEARNER ACTIVITY
                       ↓
              AI ORCHESTRATOR
                       ↓
   ┌───────────────────┼───────────────────┐
   ↓                   ↓                   ↓
Agent 1             Agent 2             Agent 3
Performance         Study Planner       Vocab Generator
Analyzer            (Daily Mission)     (Goal-Aligned)
   ↓                   ↓                   ↓
   └───────────────────┼───────────────────┘
                       ↓
               AI DECISION ENGINE
                       ↓
   ┌───────────────────┼───────────────────┐
   ↓                   ↓                   ↓
Agent 4             Agent 5             Agent 6
Quiz Agent          Revision Agent      Motivation Agent
(MCQ / Fill-Blank)  (Min-Heap Urgency)  (Encouragement)
```

1. **Agent 1 — Performance Analyzer**: Scans retention accuracy, error patterns, and detects weak words ($Accuracy < 60\%$).
2. **Agent 2 — Study Planner**: Builds today's step-by-step AI mission with estimated completion times.
3. **Agent 3 — Vocabulary Generator**: Curates tailored words matching user goals (*Job interviews, IELTS, GRE, College exams*) without duplicating existing entries.
4. **Agent 4 — Quiz Agent**: Dynamically formulates MCQs, synonyms, antonyms, and fill-in-the-blank questions targeting high-risk vocabulary.
5. **Agent 5 — Revision Agent**: Dynamically adjusts prioritization of forgotten words in the Min-Heap priority queue.
6. **Agent 6 — Motivation Agent**: Evaluates study streaks and generates personalized encouragement and recovery tasks.

---

## 🔁 Spaced Repetition (SM-2) & Min-Heap (`heapq`)

The application implements an enhanced **SuperMemo-2 (SM-2)** algorithm:

- **🟢 Easy Rating**:
  $$\text{interval} = \max(2, \text{round}(\text{interval} \times 2.0))$$
  $$\text{ease\_factor} = \min(3.2, \text{ease\_factor} + 0.15)$$
- **🟡 Medium Rating**:
  $$\text{interval} = \max(1, \text{round}(\text{interval} \times 1.5))$$
- **🔴 Hard Rating**:
  $$\text{interval} = 1 \text{ day}$$
  $$\text{ease\_factor} = \max(1.3, \text{ease\_factor} - 0.20)$$

### Min-Heap Priority Queue
Using Python's built-in `heapq`:
- **Priority Key:** `(next_review_date, urgency_score, word_id, word_dict)`
- **Lookup:** $O(1)$ peek at the most urgent overdue word.
- **Insertion / Update:** $O(\log N)$ priority adjustments.

---

## 📱 The 12 Application Pages

| # | Page | Description |
|---|------|-------------|
| 1 | 🏠 **Dashboard** | 8 statistic cards, daily goal progress, Word of the Day, Daily AI Mission, and recent activity. |
| 2 | ➕ **Add Vocabulary** | AI profile generation with Telugu translations, phonetic mnemonics, pronunciation, and categories. |
| 3 | 📚 **My Vocabulary** | Wordbook cards with filters and instant mnemonic style transformations (*Funnier, Simpler, Telugu, Story*). |
| 4 | 🔄 **Today's Review** | Min-Heap priority flashcards with Easy/Medium/Hard grading and adaptive scheduling. |
| 5 | 🧠 **AI Mentor** | Conversational AI coach with contextual memory of weak words and quick action prompts. |
| 6 | 🤖 **Agentic AI Coach** | Visual 6-agent orchestration dashboard with real-time reasoning trail and actionable study plan. |
| 7 | 📝 **AI Quiz** | Targeted 5-question challenges (*Meaning Match, Synonym, Antonym, Fill-in-the-blank*) logged to `quiz_history.csv`. |
| 8 | 🎴 **Flashcards** | Category-filtered study cards with front/back flip animations and rapid review navigation. |
| 9 | 📊 **Analytics** | Matplotlib charts: Learning trajectory, daily review bar chart, response distribution donut, and 7-day forecast. |
| 10 | 🔍 **Search** | Multi-criteria search with full timestamped review timeline logs. |
| 11 | 🏆 **Achievements** | Gamified badge unlock milestones (*🌱 Beginner, 📖 Word Collector, 🔥 7-Day Streak, 💎 100 Words, 🧠 Memory Master*). |
| 12 | ⚙️ **Settings** | Onboarding goals, level preferences, OpenAI API key configuration, Demo Mode, and CSV/Markdown export. |

---

## 🚀 Quick Start & Installation

### 1. Prerequisites
- Python 3.10 or higher

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. (Optional) Configure OpenAI API Key
Create a `.env` file from `.env.example`:
```env
OPENAI_API_KEY=sk-...
```
> *Note: If no API key is provided, the application automatically runs in **🧪 Hackathon Demo Mode** with offline heuristics and pre-configured responses.*

### 4. Run the Application
```bash
streamlit run app.py
```
Or simply double-click [**`run.bat`**](run.bat) on Windows.

---

## 🧪 Quick Demo Login
- **Username:** `demo_user`
- **Password:** `demo123`
*(Or click the **"⚡ Instant Demo Login"** button on the landing screen)*

---

## 🎤 Hackathon Presentation Flow

1. **Step 1: Landing & Login**
   - Demonstrate the dark-mode glassmorphic interface and click **⚡ Instant Demo Login**.
2. **Step 2: Home Dashboard & Metrics**
   - Point out the 8 statistic cards, daily goal progress, and Word of the Day.
3. **Step 3: 🤖 Agentic AI Coach**
   - Click **🤖 Agentic AI Coach** to demonstrate the live 6-agent loop, diagnostic reasoning trail, and generated daily plan.
4. **Step 4: AI Enrichment & Telugu Mnemonics**
   - Go to **➕ Add Vocabulary**, enter `"Quixotic"`, and generate Telugu explanations and hilarious mnemonics.
5. **Step 5: 🔄 Today's Review & Min-Heap Scheduling**
   - Flip cards in **Today's Review**, rate a word **🔴 Hard**, and show how the Min-Heap immediately reschedules it for tomorrow.
6. **Step 6: 📝 Dynamic AI Quiz & 📊 Analytics**
   - Complete an AI Quiz challenge and view the generated Matplotlib charts and ranked weak words diagnostic.
