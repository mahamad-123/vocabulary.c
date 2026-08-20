"""
Smart Vocabulary Trainer — AI Voice Mentor + Agentic AI + Spaced Repetition
Main Streamlit Router with 14 Dedicated Application Pages, Push-To-Talk Voice Assistant,
English Conversation Partner, and Multi-Agent Orchestrator.
"""

import os
from datetime import date, datetime
import streamlit as st
import pandas as pd

# Core modules
from core import auth
from core import storage
from core import spaced_repetition as srs
from core.heap_manager import VocabHeapManager
from core import ai
from core import agent
from core import voice
from core import analytics
from core import utils

# ---------------------------------------------------------
# Page Config & Custom Design System
# ---------------------------------------------------------
st.set_page_config(
    page_title="Smart Vocabulary Trainer — AI Voice Mentor & SRS",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

utils.inject_custom_css()

# ---------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if "user" not in st.session_state:
    st.session_state["user"] = None

if "heap_manager" not in st.session_state:
    st.session_state["heap_manager"] = VocabHeapManager()

if "custom_api_key" not in st.session_state:
    st.session_state["custom_api_key"] = os.getenv("OPENAI_API_KEY", "")

if "review_index" not in st.session_state:
    st.session_state["review_index"] = 0

if "card_revealed" not in st.session_state:
    st.session_state["card_revealed"] = False

if "flashcard_idx" not in st.session_state:
    st.session_state["flashcard_idx"] = 0

if "flashcard_revealed" not in st.session_state:
    st.session_state["flashcard_revealed"] = False

if "daily_quote" not in st.session_state:
    st.session_state["daily_quote"] = ai.generate_motivational_quote(st.session_state["custom_api_key"])

if "word_of_the_day" not in st.session_state:
    st.session_state["word_of_the_day"] = ai.generate_word_of_day("Intermediate", "General", st.session_state["custom_api_key"])

if "mentor_messages" not in st.session_state:
    st.session_state["mentor_messages"] = [
        {"role": "assistant", "content": "👋 Hello! I am your personal **AI Vocabulary Mentor**. Ask me questions, request mnemonics in English or Telugu, or ask me to explain difficult words with memorable stories!"}
    ]

if "conversation_messages" not in st.session_state:
    st.session_state["conversation_messages"] = [
        {"role": "assistant", "content": "Hello! Welcome to our English Conversation Practice. I am your roleplay dialogue partner. Choose a topic and speak or type your reply!"}
    ]

if "voice_last_speech" not in st.session_state:
    st.session_state["voice_last_speech"] = ""

if "voice_ai_response" not in st.session_state:
    st.session_state["voice_ai_response"] = ""

if "quiz_state" not in st.session_state:
    st.session_state["quiz_state"] = {
        "active": False,
        "score": 0,
        "question_idx": 0,
        "questions": [],
        "answered": False,
        "selected_opt": None,
        "question_type": "Meaning Match"
    }

if "voice_quiz_state" not in st.session_state:
    st.session_state["voice_quiz_state"] = {
        "active": False,
        "score": 0,
        "question_idx": 0,
        "questions": [],
        "last_feedback": None,
        "completed": False
    }

if "agent_result" not in st.session_state:
    st.session_state["agent_result"] = None


# =========================================================
# AUTHENTICATION SCREEN (LOGIN & REGISTER)
# =========================================================
if not st.session_state["authenticated"]:
    st.markdown('<div class="main-header" style="text-align:center; font-size:2.8rem; margin-top:20px;">🧠 Smart Vocabulary Trainer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text" style="text-align:center; font-size:1.15rem; margin-bottom:35px;">AI Voice Mentor • English Conversation Partner • Spaced Repetition (SM-2)</div>', unsafe_allow_html=True)

    auth_col1, auth_col2 = st.columns([6, 5], gap="large")

    with auth_col1:
        st.markdown("""
        <div style="background:linear-gradient(145deg, #1E293B 0%, #0F172A 100%); border:1px solid #334155; border-radius:20px; padding:28px; box-shadow: 0 10px 30px rgba(0,0,0,0.35);">
            <h3 style="color:#818CF8; font-weight:800; margin-bottom:16px;">✨ What Makes This Platform Unique?</h3>
            
            <div style="margin-bottom:14px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">🎤 AI Voice Mentor & Push-to-Talk</div>
                <div style="color:#94A3B8; font-size:0.88rem;">Speak directly to your AI tutor to learn words, take verbal quizzes, and hear instant native English pronunciation.</div>
            </div>

            <div style="margin-bottom:14px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">💬 English Conversation Roleplay</div>
                <div style="color:#94A3B8; font-size:0.88rem;">Practice Job Interviews, Travel, and Academics with real-time feedback on Vocabulary %, Grammar %, and Fluency %.</div>
            </div>

            <div style="margin-bottom:14px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">🤖 Autonomous 6-Agent AI Coach</div>
                <div style="color:#94A3B8; font-size:0.88rem;">Multi-agent loop that analyzes weak words, plans daily revision, and adapts study schedules.</div>
            </div>

            <div style="margin-bottom:14px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">🧠 Min-Heap Spaced Repetition (SM-2)</div>
                <div style="color:#94A3B8; font-size:0.88rem;">Python <code>heapq</code> priority queue prioritizes words with earliest review dates for optimal retention.</div>
            </div>

            <div>
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">💡 Telugu & Multi-Style Mnemonics</div>
                <div style="color:#94A3B8; font-size:0.88rem;">Generate funny, simple, story-based, and regional Telugu mnemonics that permanently anchor words.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with auth_col2:
        auth_tab1, auth_tab2 = st.tabs(["🔐 Sign In", "📝 Create Account"])

        with auth_tab1:
            st.markdown("#### Welcome Back!")
            login_id = st.text_input("Username or Email", placeholder="demo_user or your email", key="auth_login_id")
            login_pwd = st.text_input("Password", type="password", placeholder="••••••••", key="auth_login_pwd")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🚀 Sign In", type="primary", use_container_width=True):
                success, msg, user_data = auth.authenticate_user(login_id, login_pwd)
                if success:
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user_data
                    storage.seed_user_defaults_if_empty(user_data["user_id"])
                    st.toast(f"Welcome back, {user_data['name']}!")
                    st.rerun()
                else:
                    st.error(msg)

            st.markdown("""
            <div style="text-align:center; margin:16px 0; color:#64748B; font-weight:600; font-size:0.85rem;">
                ── OR QUICK HACKATHON ACCESS ──
            </div>
            """, unsafe_allow_html=True)

            if st.button("⚡ Instant Demo Login (Alex Mercer)", use_container_width=True):
                success, msg, user_data = auth.authenticate_user("demo_user", "demo123")
                if success:
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user_data
                    storage.seed_user_defaults_if_empty(user_data["user_id"])
                    st.rerun()

        with auth_tab2:
            st.markdown("#### Start Your Vocabulary Journey")
            reg_name = st.text_input("Full Name", placeholder="e.g. Jane Doe", key="reg_full_name")
            reg_username = st.text_input("Username *", placeholder="e.g. janedoe", key="reg_uname")
            reg_email = st.text_input("Email Address *", placeholder="e.g. jane@example.com", key="reg_mail")
            reg_pwd1 = st.text_input("Password *", type="password", placeholder="At least 4 characters", key="reg_p1")
            reg_pwd2 = st.text_input("Confirm Password *", type="password", placeholder="Repeat password", key="reg_p2")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("✨ Register & Start Learning", type="primary", use_container_width=True):
                if reg_pwd1 != reg_pwd2:
                    st.error("Passwords do not match. Please try again.")
                else:
                    success, msg, user_data = auth.register_user(reg_username, reg_name, reg_email, reg_pwd1)
                    if success:
                        st.session_state["authenticated"] = True
                        st.session_state["user"] = user_data
                        storage.seed_user_defaults_if_empty(user_data["user_id"])
                        st.success("🎉 Account created successfully!")
                        st.rerun()
                    else:
                        st.error(msg)

    st.stop()


# =========================================================
# AUTHENTICATED APPLICATION
# =========================================================
current_user = st.session_state["user"]
current_user_id = current_user.get("user_id", "u-demo")
current_user_name = current_user.get("name", "User")
current_username = current_user.get("username", "user")

# Load scoped user data
vocab_df = storage.load_vocabulary(user_id=current_user_id)
history_df = storage.load_history(user_id=current_user_id)
quiz_history_df = storage.load_quiz_history(user_id=current_user_id)
conv_history_df = storage.load_conversation_history(user_id=current_user_id)
user_settings = storage.get_user_settings(user_id=current_user_id)

# Sync Heap Manager
heap_mgr: VocabHeapManager = st.session_state["heap_manager"]
heap_mgr.build_heap(vocab_df)

# Global metrics for current user
total_words = len(vocab_df)
due_words = heap_mgr.get_due_words(date.today())
due_count = len(due_words)
streak_days = utils.calculate_streak(history_df)
accuracy_pct = utils.calculate_overall_accuracy(history_df)
total_reviews = len(history_df)
total_quizzes = len(quiz_history_df)
total_convs = len(conv_history_df)

# Mastered count (SRS Mature)
mature_words_count = 0
if not vocab_df.empty and "interval" in vocab_df.columns:
    mature_words_count = (vocab_df["interval"].astype(int) > 21).sum()

# Learning Level
learner_level, level_pct, next_level_tier = utils.calculate_learning_level(total_words)

# Weak words
weak_words_list = []
if not vocab_df.empty:
    weak_df = analytics.get_weak_words_dataframe(vocab_df, history_df)
    weak_words_list = weak_df[weak_df["Risk Level"] == "High"]["Word"].tolist()
weak_count = len(weak_words_list)


# ---------------------------------------------------------
# Sidebar Navigation (14 Distinct Pages)
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:12px;">
        <span style="font-size: 2.2rem;">🧠</span>
        <div>
            <div style="font-size:1.2rem; font-weight:800; color:#F8FAFC; line-height:1.2;">SmartVocab</div>
            <div style="font-size:0.75rem; color:#818CF8; font-weight:600;">AI Voice Mentor & Coach</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # User Profile Card
    st.markdown(f"""
    <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:10px 14px; margin-bottom:14px; display:flex; justify-content:space-between; align-items:center;">
        <div>
            <div style="font-weight:700; color:#F8FAFC; font-size:0.9rem;">👤 {current_user_name}</div>
            <div style="color:#94A3B8; font-size:0.75rem;">Level: <strong style="color:#818CF8;">{learner_level}</strong></div>
        </div>
        <span style="background:rgba(99,102,241,0.2); color:#818CF8; padding:2px 8px; border-radius:8px; font-size:0.72rem; font-weight:600;">{user_settings.get('goal', 'General')}</span>
    </div>
    """, unsafe_allow_html=True)

    # API Status Chip
    api_active = bool(ai.get_active_api_key(st.session_state.get("custom_api_key")))
    if api_active:
        st.markdown('<span style="background:rgba(16,185,129,0.2); color:#34D399; padding:3px 10px; border-radius:12px; font-size:0.78rem; font-weight:600;">🟢 OpenAI Connected</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span style="background:rgba(245,158,11,0.2); color:#FBBF24; padding:3px 10px; border-radius:12px; font-size:0.78rem; font-weight:600;">🟡 Demo / Offline Mode</span>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 14 Navigation Pages
    due_label = f" ({due_count})" if due_count > 0 else ""
    page = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "➕ Add Vocabulary",
            "📚 My Vocabulary",
            f"🔄 Today's Review{due_label}",
            "🧠 AI Mentor",
            "🎤 Voice Mentor",
            "🤖 Agentic Coach",
            "📝 AI Quiz",
            "🎴 Flashcards",
            "💬 English Conversation",
            "📊 Analytics",
            "🏆 Achievements",
            "🔍 Search",
            "⚙️ Settings"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown(f"**🔥 Streak:** `{streak_days} Days` | **Due:** `{due_count}`")
    st.markdown(f"**🎯 Accuracy:** `{accuracy_pct}%` | **Words:** `{total_words}`")

    st.markdown("---")
    if st.button("🚪 Log Out", use_container_width=True):
        st.session_state["authenticated"] = False
        st.session_state["user"] = None
        st.rerun()


# =========================================================
# 1. 🏠 DASHBOARD
# =========================================================
if page == "🏠 Dashboard":
    st.markdown(f'<div class="main-header">Welcome, {current_user_name}! 👋</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header-text">Your AI-powered personal English vocabulary coach • Learning Goal: <strong>{user_settings.get("goal", "General")}</strong></div>', unsafe_allow_html=True)

    # Motivational Quote Banner
    quote_data = st.session_state["daily_quote"]
    col_q1, col_q2 = st.columns([11, 1])
    with col_q1:
        st.markdown(f"""
        <div class="quote-banner">
            <span style="font-size:1.05rem; font-style:italic;">"{quote_data.get('quote', '')}"</span>
            <div style="font-size:0.82rem; color:#A5B4FC; margin-top:4px; font-weight:600;">— {quote_data.get('author', 'Unknown')}</div>
        </div>
        """, unsafe_allow_html=True)
    with col_q2:
        if st.button("🔄", help="Get new inspirational quote"):
            st.session_state["daily_quote"] = ai.generate_motivational_quote(st.session_state["custom_api_key"])
            st.rerun()

    # 8 Statistic Cards
    r1_c1, r1_c2, r1_c3, r1_c4 = st.columns(4)
    with r1_c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Words</div>
            <div class="metric-value" style="color:#818CF8;">{total_words}</div>
            <div style="font-size:0.75rem; color:#94A3B8;">In Your Wordbook</div>
        </div>
        """, unsafe_allow_html=True)
    with r1_c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Words Mastered</div>
            <div class="metric-value" style="color:#10B981;">{mature_words_count}</div>
            <div style="font-size:0.75rem; color:#94A3B8;">Mature SRS Stage</div>
        </div>
        """, unsafe_allow_html=True)
    with r1_c3:
        due_col = "#EF4444" if due_count > 0 else "#10B981"
        st.markdown(f"""
        <div class="metric-card" style="border-color:{due_col};">
            <div class="metric-label">Due Today</div>
            <div class="metric-value" style="color:{due_col};">{due_count}</div>
            <div style="font-size:0.75rem; color:#94A3B8;">Min-Heap Queue</div>
        </div>
        """, unsafe_allow_html=True)
    with r1_c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Streak</div>
            <div class="metric-value" style="color:#F59E0B;">🔥 {streak_days}</div>
            <div style="font-size:0.75rem; color:#94A3B8;">Consecutive Days</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)

    r2_c1, r2_c2, r2_c3, r2_c4 = st.columns(4)
    with r2_c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Accuracy</div>
            <div class="metric-value" style="color:#38BDF8;">{accuracy_pct}%</div>
            <div style="font-size:0.75rem; color:#94A3B8;">Recall Retention</div>
        </div>
        """, unsafe_allow_html=True)
    with r2_c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Reviews</div>
            <div class="metric-value" style="color:#A78BFA;">{total_reviews}</div>
            <div style="font-size:0.75rem; color:#94A3B8;">All-Time Logs</div>
        </div>
        """, unsafe_allow_html=True)
    with r2_c3:
        weak_col = "#F43F5E" if weak_count > 0 else "#10B981"
        st.markdown(f"""
        <div class="metric-card" style="border-color:{weak_col};">
            <div class="metric-label">Weak Words</div>
            <div class="metric-value" style="color:{weak_col};">{weak_count}</div>
            <div style="font-size:0.75rem; color:#94A3B8;">High-Risk Retention</div>
        </div>
        """, unsafe_allow_html=True)
    with r2_c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Learning Level</div>
            <div class="metric-value" style="color:#FBBF24; font-size:1.5rem;">{learner_level}</div>
            <div style="font-size:0.75rem; color:#94A3B8;">Next: {next_level_tier}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Goal Progress & Recommendation Bar
    goal_target = user_settings.get("daily_goal_words", 5)
    reviewed_today = 0
    if not history_df.empty and "timestamp" in history_df.columns:
        today_date = date.today()
        history_df_copy = history_df.copy()
        history_df_copy["date"] = pd.to_datetime(history_df_copy["timestamp"]).dt.date
        reviewed_today = len(history_df_copy[history_df_copy["date"] == today_date])

    goal_progress = min(1.0, reviewed_today / max(1, goal_target))
    st.markdown(f"#### 🎯 Today's Learning Goal ({reviewed_today}/{goal_target} reviews completed)")
    st.progress(goal_progress)

    # AI Mentor Recommendation Alert
    if weak_count > 0:
        st.info(f"🎯 **Your AI Mentor recommends:** Reviewing your **{weak_count} high-risk words** ({', '.join(weak_words_list[:3])}) before learning new words.")
    else:
        st.success("🌟 **Your AI Mentor recommends:** Great recall stability! Take an AI Quiz or expand your vocabulary with 3 new words.")

    st.markdown("<br>", unsafe_allow_html=True)

    # Word of the Day + Daily AI Mission
    c_left, c_right = st.columns([7, 5])

    with c_left:
        st.markdown("### 🌟 Word of the Day")
        wotd = st.session_state["word_of_the_day"]
        wotd_word = wotd.get("word", "")

        st.markdown(f"""
        <div class="flashcard-wrapper" style="padding:22px; border-color:#8B5CF6;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="flashcard-word" style="font-size:2rem;">{wotd_word}</span>
                <div>
                    <span class="flashcard-meta">{wotd.get('part_of_speech', 'Word')}</span>
                    <span class="flashcard-meta" style="border-color:#F59E0B; color:#FBBF24;">{wotd.get('difficulty', 'Medium')}</span>
                </div>
            </div>
            <div style="font-size:1.1rem; color:#F8FAFC; margin:8px 0; font-weight:600;">{wotd.get('meaning', '')}</div>
            <div style="color:#94A3B8; font-size:0.9rem; margin-bottom:10px;">{wotd.get('explanation', '')}</div>
            {f'<div class="flashcard-telugu">🇮🇳 <strong>Telugu:</strong> {wotd.get("telugu_explanation")}</div>' if wotd.get("telugu_explanation") else ''}
            <div class="flashcard-mnemonic">💡 <strong>Mnemonic:</strong> {wotd.get('mnemonic', '')}</div>
            <div class="flashcard-example">📝 "{wotd.get('example', '')}"</div>
        </div>
        """, unsafe_allow_html=True)
        utils.render_voice_button(wotd_word, label=f"🔊 Listen '{wotd_word}'")

        w_col1, w_col2 = st.columns([3, 2])
        with w_col1:
            already_saved = not vocab_df.empty and (vocab_df["word"].str.lower() == wotd_word.lower()).any()
            if already_saved:
                st.info("✅ This word is in your vocabulary collection.")
            else:
                if st.button("➕ Add Word of the Day to My Wordbook", type="primary", use_container_width=True):
                    try:
                        storage.add_word_to_storage(wotd, user_id=current_user_id)
                        st.success(f"Added '{wotd_word}' to vocabulary!")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
        with w_col2:
            if st.button("🎲 Generate New Word", use_container_width=True):
                st.session_state["word_of_the_day"] = ai.generate_word_of_day(learner_level, user_settings.get("goal", "General"), st.session_state["custom_api_key"])
                st.rerun()

    with c_right:
        st.markdown("### 🔥 Today's AI Mission")
        st.markdown(f"""
        <div style="background:linear-gradient(145deg, #1E293B 0%, #0F172A 100%); border:1px solid #6366F1; border-radius:18px; padding:20px; margin-bottom:16px;">
            <div style="font-size:1.05rem; font-weight:700; color:#A5B4FC; margin-bottom:10px;">Estimated Time: {user_settings.get('daily_minutes_target', 15)} minutes</div>
            <div style="color:#E2E8F0; font-size:0.92rem; line-height:1.6;">
                <div>{'✅' if due_count == 0 else '⏳'} <strong>Step 1:</strong> Review {due_count} due words in SRS queue</div>
                <div>{'✅' if weak_count == 0 else '⏳'} <strong>Step 2:</strong> Master high-risk words ({weak_words_list[0] if weak_words_list else 'Meticulous'})</div>
                <div>⏳ <strong>Step 3:</strong> Learn {user_settings.get('daily_goal_words', 5)} new {user_settings.get('goal', 'General')} words</div>
                <div>⏳ <strong>Step 4:</strong> Complete 5-question AI Quiz Challenge</div>
                <div>⏳ <strong>Step 5:</strong> 2-Minute Spoken English practice</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🎤 Talk to AI Voice Mentor", type="primary", use_container_width=True):
            st.info("👈 Select **🎤 Voice Mentor** from the sidebar to speak commands or practice conversation!")


# =========================================================
# 2. ➕ ADD VOCABULARY
# =========================================================
elif page == "➕ Add Vocabulary":
    st.markdown('<div class="main-header">➕ Add New Vocabulary</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Add any English word to automatically generate meanings, Telugu explanations, phonetic mnemonics, and examples.</div>', unsafe_allow_html=True)

    if "generated_word_data" not in st.session_state:
        st.session_state["generated_word_data"] = None

    c_in, c_prev = st.columns([5, 7])

    with c_in:
        st.markdown("### 1. Word Input")
        new_word = st.text_input("Vocabulary Word *", placeholder="e.g. Ephemeral, Quixotic, Perspicacious...").strip()
        custom_meaning = st.text_input("Optional Meaning / Clue", placeholder="Leave blank for AI definition").strip()
        cat_choice = st.selectbox(
            "Category / Topic",
            ["General Vocabulary", "Job interviews", "IELTS", "College exams", "Competitive exams", "Communication Skills", "Academic & GRE"]
        )

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("✨ Generate with AI", type="primary", use_container_width=True, disabled=not bool(new_word)):
            with st.spinner(f"Generating AI mnemonics, Telugu tips, and linguistic profile for '{new_word}'..."):
                gen = ai.generate_vocabulary(
                    word=new_word,
                    user_meaning=custom_meaning if custom_meaning else None,
                    category=cat_choice,
                    api_key=st.session_state["custom_api_key"]
                )
                st.session_state["generated_word_data"] = gen
                st.success(f"Generated profile for '{new_word}'!")

    with c_prev:
        st.markdown("### 2. Preview & Save")
        gen_data = st.session_state["generated_word_data"]

        if gen_data:
            with st.form("save_vocab_form"):
                st.markdown(f"**Word:** `{gen_data.get('word', '')}` *(Source: {gen_data.get('source', 'AI')})*")
                utils.render_voice_button(gen_data.get('word', ''), label=f"🔊 Listen '{gen_data.get('word', '')}'")
                
                f_meaning = st.text_area("Dictionary Meaning", value=gen_data.get("meaning", ""), height=65)
                f_exp = st.text_area("Simple Explanation", value=gen_data.get("explanation", ""), height=65)
                f_telugu_exp = st.text_area("🇮🇳 Telugu-Friendly Explanation", value=gen_data.get("telugu_explanation", ""), height=65)
                f_mnemonic = st.text_area("💡 AI Mnemonic", value=gen_data.get("mnemonic", ""), height=70)
                f_telugu_mne = st.text_area("🇮🇳 Telugu Mnemonic", value=gen_data.get("telugu_mnemonic", ""), height=65)
                f_example = st.text_area("📝 Example Sentence", value=gen_data.get("example", ""), height=65)

                c1, c2, c3 = st.columns(3)
                with c1:
                    f_synonyms = st.text_input("Synonyms", value=gen_data.get("synonyms", ""))
                with c2:
                    f_antonyms = st.text_input("Antonyms", value=gen_data.get("antonyms", ""))
                with c3:
                    f_diff = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=["Easy", "Medium", "Hard"].index(gen_data.get("difficulty", "Medium")) if gen_data.get("difficulty") in ["Easy", "Medium", "Hard"] else 1)

                c4, c5 = st.columns(2)
                with c4:
                    f_pos = st.text_input("Part of Speech", value=gen_data.get("part_of_speech", "Adjective"))
                with c5:
                    f_pron = st.text_input("Pronunciation Guide", value=gen_data.get("pronunciation", ""))

                f_tip = st.text_input("Memory Tip", value=gen_data.get("memory_tip", ""))
                f_related = st.text_input("Related Words", value=gen_data.get("related_words", ""))

                save_btn = st.form_submit_button("💾 Save to Wordbook & Schedule in SRS", type="primary", use_container_width=True)
                if save_btn:
                    try:
                        record = {
                            "word": gen_data.get("word", "").strip().title(),
                            "meaning": f_meaning.strip(),
                            "explanation": f_exp.strip(),
                            "telugu_explanation": f_telugu_exp.strip(),
                            "mnemonic": f_mnemonic.strip(),
                            "telugu_mnemonic": f_telugu_mne.strip(),
                            "example": f_example.strip(),
                            "synonyms": f_synonyms.strip(),
                            "antonyms": f_antonyms.strip(),
                            "difficulty": f_diff,
                            "part_of_speech": f_pos.strip(),
                            "category": cat_choice,
                            "pronunciation": f_pron.strip(),
                            "memory_tip": f_tip.strip(),
                            "related_words": f_related.strip(),
                            "review_count": 0,
                            "ease_factor": 2.5,
                            "interval": 0,
                            "next_review_date": date.today().isoformat()
                        }
                        saved = storage.add_word_to_storage(record, user_id=current_user_id)
                        heap_mgr.push_word(saved)
                        st.session_state["generated_word_data"] = None
                        st.success(f"🎉 '{record['word']}' successfully saved and added to Min-Heap!")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
        else:
            st.info("👈 Enter a word on the left and click **✨ Generate with AI** to view and customize its mnemonic.")


# =========================================================
# 3. 📚 MY VOCABULARY
# =========================================================
elif page == "📚 My Vocabulary":
    st.markdown('<div class="main-header">📚 My Vocabulary Wordbook</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Browse your collection, listen to native pronunciation, regenerate mnemonics with custom styles, and manage words.</div>', unsafe_allow_html=True)

    if vocab_df.empty:
        st.info("No words in your wordbook yet. Add your first word in the **➕ Add Vocabulary** tab!")
    else:
        col_f1, col_f2, col_f3, col_f4 = st.columns([4, 3, 3, 2])
        with col_f1:
            search_txt = st.text_input("🔎 Search word, meaning, mnemonic...", placeholder="Search term...").strip().lower()
        with col_f2:
            cat_list = ["All Categories"] + sorted(list(set(vocab_df["category"].dropna().unique())))
            sel_cat = st.selectbox("Category", cat_list)
        with col_f3:
            diff_list = ["All Difficulties", "Easy", "Medium", "Hard"]
            sel_diff = st.selectbox("Difficulty", diff_list)
        with col_f4:
            stage_list = ["All Stages", "New", "Learning", "Young", "Mature"]
            sel_stage = st.selectbox("SRS Stage", stage_list)

        filtered = vocab_df.copy()
        if search_txt:
            filtered = filtered[
                filtered["word"].str.lower().str.contains(search_txt) |
                filtered["meaning"].str.lower().str.contains(search_txt) |
                filtered["mnemonic"].str.lower().str.contains(search_txt) |
                filtered["synonyms"].str.lower().str.contains(search_txt)
            ]
        if sel_cat != "All Categories":
            filtered = filtered[filtered["category"] == sel_cat]
        if sel_diff != "All Difficulties":
            filtered = filtered[filtered["difficulty"] == sel_diff]
        if sel_stage != "All Stages":
            filtered = filtered[filtered["mastery"] == sel_stage]

        st.caption(f"Showing {len(filtered)} of {len(vocab_df)} vocabulary words")

        for _, row in filtered.iterrows():
            w_id = row.get("id", "")
            w_word = row.get("word", "")
            w_stage = row.get("mastery", "Learning")

            with st.expander(f"**{w_word}** ({row.get('part_of_speech', 'Word')}) — `{row.get('difficulty', 'Medium')}` | Stage: {w_stage} | Next: {row.get('next_review_date', 'N/A')}"):
                c_detail1, c_detail2 = st.columns([7, 5])
                with c_detail1:
                    st.markdown(f"**📖 Meaning:** {row.get('meaning', '')}")
                    if row.get('explanation'):
                        st.markdown(f"**💡 Explanation:** {row.get('explanation', '')}")
                    if row.get('telugu_explanation'):
                        st.markdown(f"**🇮🇳 Telugu Meaning:** *{row.get('telugu_explanation', '')}*")
                    
                    st.markdown(f"**💡 Mnemonic:** `{row.get('mnemonic', '')}`")
                    if row.get('telugu_mnemonic'):
                        st.markdown(f"**🇮🇳 Telugu Mnemonic:** `{row.get('telugu_mnemonic', '')}`")
                    
                    st.markdown(f"**📝 Example:** *\"{row.get('example', '')}\"*")
                    st.markdown(f"**Synonyms:** {row.get('synonyms', 'None')} | **Antonyms:** {row.get('antonyms', 'None')}")
                    if row.get('memory_tip'):
                        st.markdown(f"**🧠 Memory Tip:** {row.get('memory_tip', '')}")
                    utils.render_voice_button(w_word, label=f"🔊 Listen '{w_word}'")

                with c_detail2:
                    st.markdown(f"""
                    <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:12px; font-size:0.85rem;">
                        <div><strong>Category:</strong> <code>{row.get('category', 'General')}</code></div>
                        <div><strong>SRS Interval:</strong> <code>{row.get('interval', 1)} days</code></div>
                        <div><strong>Ease Factor:</strong> <code>{row.get('ease_factor', 2.5)}</code></div>
                        <div><strong>Review Count:</strong> <code>{row.get('review_count', 0)}</code></div>
                        <div><strong>Next Review:</strong> <code>{row.get('next_review_date', '')}</code></div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("##### 🎨 Regenerate Mnemonic Style")
                    mne_style = st.selectbox("Choose Style", ["funnier", "simpler", "telugu", "story", "standard"], key=f"mne_sel_{w_id}")
                    if st.button("✨ Transform Mnemonic", key=f"btn_mne_{w_id}"):
                        with st.spinner("Generating new mnemonic style..."):
                            new_mne = ai.generate_mnemonic(w_word, mne_style, row.get("meaning", ""), st.session_state["custom_api_key"])
                            storage.update_word_in_storage(w_id, {"mnemonic": new_mne})
                            st.success(f"Updated mnemonic for '{w_word}'!")
                            st.rerun()

                    if st.button("🗑️ Delete Word", key=f"del_{w_id}", use_container_width=True):
                        storage.delete_word_from_storage(w_id)
                        st.toast(f"Deleted '{w_word}'")
                        st.rerun()


# =========================================================
# 4. 🔄 TODAY'S REVIEW (SRS ENGINE)
# =========================================================
elif "Today's Review" in page:
    st.markdown('<div class="main-header">🔄 Today\'s Spaced Repetition Review</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Review scheduled words prioritized by the Min-Heap. Grade your recall to adapt future intervals.</div>', unsafe_allow_html=True)

    due_words = heap_mgr.get_due_words(date.today())
    total_due_count = len(due_words)

    if total_due_count == 0:
        st.balloons()
        st.markdown("""
        <div style="text-align:center; padding:40px 20px; background:linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border:2px solid #10B981; border-radius:24px; margin:20px 0;">
            <div style="font-size:3.5rem; margin-bottom:10px;">🎉</div>
            <h2 style="color:#34D399; font-weight:800;">All Due Words Reviewed!</h2>
            <p style="color:#94A3B8; font-size:1.05rem; max-width:600px; margin:8px auto;">
                Great work! You have completed all scheduled vocabulary for today.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📅 Upcoming Review Schedule (Next 7 Days)")
        schedule = heap_mgr.get_upcoming_schedule(7, date.today())
        fig = analytics.plot_upcoming_forecast(schedule)
        st.pyplot(fig)

    else:
        current_idx = min(st.session_state["review_index"], total_due_count - 1)
        if current_idx < 0:
            current_idx = 0
            st.session_state["review_index"] = 0

        current_word = due_words[current_idx]
        word_text = current_word.get("word", "")
        word_id = current_word.get("id", "")

        progress_val = (current_idx + 1) / total_due_count
        st.progress(progress_val, text=f"Reviewing word {current_idx + 1} of {total_due_count} ({round(progress_val*100)}%)")

        is_revealed = st.session_state["card_revealed"]

        st.markdown(f"""
        <div class="flashcard-wrapper">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="flashcard-word">{word_text}</span>
                <div>
                    <span class="flashcard-meta">{current_word.get('part_of_speech', 'Word')}</span>
                    <span class="flashcard-meta" style="border-color:#F59E0B; color:#FBBF24;">{current_word.get('difficulty', 'Medium')}</span>
                    <span class="flashcard-meta" style="border-color:#10B981; color:#34D399;">Interval: {current_word.get('interval', 1)}d</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if not is_revealed:
            st.markdown("""
            <div style="text-align:center; padding:25px 0 10px 0; color:#94A3B8; font-size:1.1rem; font-style:italic;">
                🤔 What does this word mean? Try to recall its mnemonic...
            </div>
            </div>
            """, unsafe_allow_html=True)
            utils.render_voice_button(word_text, label=f"🔊 Listen '{word_text}'")

            if st.button("👀 Show Answer (Reveal Meaning & Mnemonic)", type="primary", use_container_width=True):
                st.session_state["card_revealed"] = True
                st.rerun()

        else:
            st.markdown(f"""
            <div style="margin-top:16px;">
                <div style="font-size:1.25rem; font-weight:700; color:#F8FAFC; margin-bottom:6px;">
                    📖 Meaning: {current_word.get('meaning', '')}
                </div>
                <div style="color:#CBD5E1; font-size:0.98rem; margin-bottom:12px;">
                    {current_word.get('explanation', '')}
                </div>
                {f'<div class="flashcard-telugu">🇮🇳 <strong>Telugu Meaning:</strong> {current_word.get("telugu_explanation")}</div>' if current_word.get("telugu_explanation") else ''}
                <div class="flashcard-mnemonic">
                    💡 <strong>AI Mnemonic:</strong> {current_word.get('mnemonic', '')}
                </div>
                {f'<div class="flashcard-telugu" style="border-color:#F59E0B;">🇮🇳 <strong>Telugu Mnemonic:</strong> {current_word.get("telugu_mnemonic")}</div>' if current_word.get("telugu_mnemonic") else ''}
                <div class="flashcard-example">
                    📝 <strong>Example:</strong> "{current_word.get('example', '')}"
                </div>
            </div>
            </div>
            """, unsafe_allow_html=True)
            utils.render_voice_button(word_text, label=f"🔊 Listen '{word_text}'")

            st.markdown("#### Rate your recall:")
            btn1, btn2, btn3 = st.columns(3)

            old_interval = int(current_word.get("interval", 1))
            old_ease = float(current_word.get("ease_factor", 2.5))
            review_count = int(current_word.get("review_count", 0))

            with btn1:
                if st.button("🔴 Hard\n\n(Reset to 1 Day)", use_container_width=True, help="I struggled or forgot completely"):
                    new_inv, new_ease, new_rc, next_date, mastery = srs.calculate_next_review(old_interval, old_ease, review_count, "hard")
                    storage.log_review(word_id, word_text, "hard", old_interval, new_inv, new_ease, user_id=current_user_id)
                    storage.update_word_in_storage(word_id, {
                        "interval": new_inv,
                        "ease_factor": new_ease,
                        "review_count": new_rc,
                        "last_reviewed": date.today().isoformat(),
                        "next_review_date": next_date,
                        "mastery": mastery
                    })
                    st.session_state["card_revealed"] = False
                    st.toast(f"🔄 '{word_text}' reset for tomorrow (+1 day)")
                    st.rerun()

            with btn2:
                if st.button("🟡 Medium\n\n(Moderate Interval)", use_container_width=True, help="I remembered after thinking"):
                    new_inv, new_ease, new_rc, next_date, mastery = srs.calculate_next_review(old_interval, old_ease, review_count, "medium")
                    storage.log_review(word_id, word_text, "medium", old_interval, new_inv, new_ease, user_id=current_user_id)
                    storage.update_word_in_storage(word_id, {
                        "interval": new_inv,
                        "ease_factor": new_ease,
                        "review_count": new_rc,
                        "last_reviewed": date.today().isoformat(),
                        "next_review_date": next_date,
                        "mastery": mastery
                    })
                    st.session_state["card_revealed"] = False
                    st.toast(f"👍 '{word_text}' scheduled for {next_date} (+{new_inv}d)")
                    st.rerun()

            with btn3:
                if st.button("🟢 Easy\n\n(Double Interval)", use_container_width=True, help="I knew it instantly"):
                    new_inv, new_ease, new_rc, next_date, mastery = srs.calculate_next_review(old_interval, old_ease, review_count, "easy")
                    storage.log_review(word_id, word_text, "easy", old_interval, new_inv, new_ease, user_id=current_user_id)
                    storage.update_word_in_storage(word_id, {
                        "interval": new_inv,
                        "ease_factor": new_ease,
                        "review_count": new_rc,
                        "last_reviewed": date.today().isoformat(),
                        "next_review_date": next_date,
                        "mastery": mastery
                    })
                    st.session_state["card_revealed"] = False
                    st.toast(f"✅ '{word_text}' scheduled for {next_date} (+{new_inv}d)")
                    st.rerun()


# =========================================================
# 5. 🧠 AI MENTOR
# =========================================================
elif page == "🧠 AI Mentor":
    st.markdown('<div class="main-header">🧠 AI Vocabulary Mentor</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Your personal conversational coach. Ask questions, get mnemonic stories connecting weak words, and request tailored practice.</div>', unsafe_allow_html=True)

    # Quick Action Prompt Buttons
    st.markdown("##### Quick Prompts:")
    qp1, qp2, qp3, qp4, qp5 = st.columns(5)
    prompt_to_send = None

    with qp1:
        if st.button("🎯 What should I study?", use_container_width=True):
            prompt_to_send = "Which words should I study today based on my performance?"
    with qp2:
        if st.button("🧠 Explain my weak words", use_container_width=True):
            prompt_to_send = f"Explain my high-risk weak words ({', '.join(weak_words_list[:3]) or 'my recent words'}) and create a memorable story connecting them."
    with qp3:
        if st.button("📈 Analyze my progress", use_container_width=True):
            prompt_to_send = "Analyze my vocabulary learning streak, accuracy, and recommend next goals."
    with qp4:
        if st.button("🚀 Give me a challenge", use_container_width=True):
            prompt_to_send = "Give me an advanced vocabulary challenge sentence to use in an interview or conversation today."
    with qp5:
        if st.button("📚 Teach me 5 words", use_container_width=True):
            prompt_to_send = f"Teach me 5 advanced words for {user_settings.get('goal', 'Job interviews')} with mnemonics."

    # Display chat history
    for msg in st.session_state["mentor_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    chat_input = st.chat_input("Ask your AI Mentor a question...")
    user_query = prompt_to_send or chat_input

    if user_query:
        st.session_state["mentor_messages"].append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        user_context = {
            "weak_words": weak_words_list,
            "streak": streak_days,
            "accuracy": accuracy_pct,
            "goal": user_settings.get("goal", "General"),
            "level": learner_level,
            "total_words": total_words
        }

        with st.chat_message("assistant"):
            with st.spinner("AI Mentor is analyzing your data and crafting response..."):
                response_text = ai.chat_with_mentor(st.session_state["mentor_messages"], user_context, st.session_state["custom_api_key"])
                st.markdown(response_text)
                st.session_state["mentor_messages"].append({"role": "assistant", "content": response_text})


# =========================================================
# 6. 🎤 VOICE MENTOR (PUSH-TO-TALK ASSISTANT)
# =========================================================
elif page == "🎤 Voice Mentor":
    st.markdown('<div class="main-header">🎤 AI Voice Mentor & Push-To-Talk Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Speak naturally to your AI tutor. Ask for word definitions, request spoken quizzes, or practice listening comprehension.</div>', unsafe_allow_html=True)

    v_tab1, v_tab2, v_tab3 = st.tabs(["🎙️ Push-To-Talk Voice Assistant", "🎧 Spoken Voice Quiz", "🎴 Voice-Controlled Flashcards"])

    with v_tab1:
        c_v1, c_v2 = st.columns([5, 7])
        with c_v1:
            voice.render_push_to_talk_widget(auto_speak_text=st.session_state["voice_ai_response"])
            st.markdown("##### ⌨️ Or Type Voice Command:")
            voice_text_input = st.text_input("Command", placeholder="e.g. Teach me 5 words, What does ephemeral mean?").strip()
            submit_voice = st.button("🚀 Process Voice/Text Command", type="primary", use_container_width=True)

        with c_v2:
            st.markdown("### 🤖 AI Tutor Response")
            query_to_run = voice_text_input if (submit_voice and voice_text_input) else ""

            if query_to_run:
                st.session_state["voice_last_speech"] = query_to_run
                intent, params = voice.classify_intent(query_to_run)
                
                with st.spinner("🤖 AI Voice Mentor processing intent..."):
                    if intent == "DEFINE_WORD" and params.get("target_word"):
                        vocab_data = ai.generate_vocabulary(params["target_word"], category="General", api_key=st.session_state["custom_api_key"])
                        ans_text = f"**{vocab_data['word']}** means {vocab_data['meaning']}\n\n💡 *Mnemonic:* {vocab_data['mnemonic']}\n\n📝 *Example:* \"{vocab_data['example']}\""
                    elif intent == "TELUGU_EXPLANATION" and params.get("target_word"):
                        vocab_data = ai.generate_vocabulary(params["target_word"], category="General", api_key=st.session_state["custom_api_key"])
                        ans_text = f"**{vocab_data['word']}**:\n\n🇮🇳 *Telugu Meaning:* {vocab_data.get('telugu_explanation', 'No Telugu translation available')}\n\n💡 *Telugu Mnemonic:* {vocab_data.get('telugu_mnemonic', '')}"
                    elif intent == "GET_WORD_OF_DAY":
                        wotd = st.session_state["word_of_the_day"]
                        ans_text = f"🌟 **Word of the Day is {wotd['word']}**!\n\nMeaning: {wotd['meaning']}\n\nMnemonic: {wotd['mnemonic']}"
                    elif intent == "CHECK_PROGRESS":
                        ans_text = f"📈 **Your Progress Report:**\n- Wordbook size: **{total_words} words**\n- Retention Accuracy: **{accuracy_pct}%**\n- Active Streak: **{streak_days} consecutive days**\n- Due for review: **{due_count} words**"
                    else:
                        ans_text = ai.chat_with_mentor([{"role": "user", "content": query_to_run}], {"weak_words": weak_words_list, "streak": streak_days, "accuracy": accuracy_pct, "goal": user_settings.get("goal", "General"), "level": learner_level, "total_words": total_words}, st.session_state["custom_api_key"])

                    st.session_state["voice_ai_response"] = ans_text

            if st.session_state["voice_ai_response"]:
                st.markdown(f"""
                <div style="background:#1E293B; border:1px solid #6366F1; border-radius:16px; padding:20px; color:#F8FAFC; font-size:1.02rem; line-height:1.6;">
                    {st.session_state["voice_ai_response"]}
                </div>
                """, unsafe_allow_html=True)
                utils.render_voice_button(st.session_state["voice_ai_response"], label="🔊 Replay Spoken Audio")
            else:
                st.info("🎤 Click the microphone button or type a command to interact with your Voice Mentor.")

    with v_tab2:
        st.markdown("### 🎧 Spoken Voice Quiz")
        st.markdown("Listen to the definition, then speak or type the correct vocabulary word!")
        
        all_words_list = vocab_df.to_dict("records") if not vocab_df.empty else []
        if len(all_words_list) < 3:
            st.warning("Please add at least 3 words to start a voice quiz.")
        else:
            vq = st.session_state["voice_quiz_state"]
            if not vq["active"]:
                if st.button("🚀 Start Spoken Voice Quiz", type="primary"):
                    import random
                    sample_w = random.sample(all_words_list, min(3, len(all_words_list)))
                    st.session_state["voice_quiz_state"] = {
                        "active": True,
                        "score": 0,
                        "question_idx": 0,
                        "questions": sample_w,
                        "last_feedback": None,
                        "completed": False
                    }
                    st.rerun()
            else:
                q_idx = vq["question_idx"]
                questions = vq["questions"]

                if q_idx >= len(questions):
                    st.balloons()
                    st.success(f"🎉 Spoken Quiz Finished! Score: {vq['score']}/{len(questions)}")
                    if st.button("🔄 Start Another Voice Quiz"):
                        st.session_state["voice_quiz_state"]["active"] = False
                        st.rerun()
                else:
                    curr_word = questions[q_idx]
                    st.progress((q_idx + 1) / len(questions), text=f"Question {q_idx + 1} of {len(questions)}")
                    
                    st.markdown(f"""
                    <div style="background:#1E293B; border:1px solid #334155; border-radius:16px; padding:20px; margin:14px 0;">
                        <div style="font-size:1.15rem; font-weight:700; color:#F8FAFC;">
                            "What is the word that means: <span style='color:#818CF8;'>{curr_word['meaning']}</span>?"
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    utils.render_voice_button(f"What is the word that means: {curr_word['meaning']}?", label="🔊 Listen to Question")

                    user_ans_spk = st.text_input("Your Spoken/Typed Answer:", key=f"ans_vq_{q_idx}")
                    if st.button("Submit Answer", type="primary", key=f"sub_vq_{q_idx}"):
                        eval_res = voice.evaluate_voice_quiz_answer(curr_word["word"], curr_word["meaning"], user_ans_spk, st.session_state["custom_api_key"])
                        if eval_res["is_correct"]:
                            vq["score"] += 1
                            st.success(f"✅ {eval_res['verbal_feedback']}")
                        else:
                            st.error(f"❌ {eval_res['verbal_feedback']}")
                        
                        vq["question_idx"] += 1
                        st.rerun()

    with v_tab3:
        st.markdown("### 🎴 Voice-Controlled Flashcards")
        st.markdown("Use natural voice commands: *'Show answer'*, *'Next card'*, *'Easy'*, *'Hard'* to control your spaced repetition flow hands-free!")
        st.info("👈 Open **🔄 Today's Review** to use Spaced Repetition flashcards with integrated voice pronunciation!")


# =========================================================
# 7. 🤖 AGENTIC COACH
# =========================================================
elif page == "🤖 Agentic Coach":
    st.markdown('<div class="main-header">🤖 Agentic AI Learning Coach</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Autonomous 6-Agent Learning Loop: Observe → Analyze → Plan → Act → Measure → Adapt.</div>', unsafe_allow_html=True)

    user_payload = {
        "vocab_df": vocab_df,
        "history_df": history_df,
        "settings": user_settings,
        "due_count": due_count,
        "streak": streak_days
    }

    if st.session_state["agent_result"] is None or st.button("🔄 Re-Run Multi-Agent Analysis", type="primary"):
        with st.spinner("Agentic AI Orchestrator running 6 specialized agents..."):
            st.session_state["agent_result"] = agent.run_learning_agent(user_payload)

    agent_data = st.session_state["agent_result"]
    analysis = agent_data["analysis"]
    study_plan = agent_data["study_plan"]
    recs = agent_data["recommended_words"]

    # Top Reasoning Box
    st.markdown(f"""
    <div class="agent-box">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
            <span style="font-size:1.3rem; font-weight:800; color:#38BDF8;">🤖 AI Decision Engine Status: Active</span>
            <span style="background:rgba(56,189,248,0.2); color:#38BDF8; padding:3px 12px; border-radius:12px; font-weight:600; font-size:0.82rem;">Risk Level: {analysis['risk_level']}</span>
        </div>
        <div style="font-size:1.05rem; color:#F8FAFC; margin-bottom:8px;">
            <strong>Diagnosis:</strong> {analysis['pattern_insight']}
        </div>
        <div style="color:#94A3B8; font-size:0.92rem;">
            {agent_data['motivation_msg']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    c_plan, c_agents = st.columns([7, 5])

    with c_plan:
        st.markdown("### 📋 Today's AI-Generated Study Plan")
        st.markdown(f"**Primary Focus:** `{study_plan['primary_focus']}` | **Total Estimated Time:** `{study_plan['total_estimated_minutes']} minutes`")

        for task in study_plan["tasks"]:
            st.markdown(f"""
            <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:14px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-weight:700; color:#F8FAFC; font-size:0.98rem;">{task['icon']} Step {task['step']}: {task['title']}</div>
                    <div style="color:#94A3B8; font-size:0.85rem; margin-top:3px;">{task['description']}</div>
                </div>
                <span style="background:rgba(99,102,241,0.2); color:#818CF8; padding:4px 10px; border-radius:8px; font-size:0.8rem; font-weight:600;">{task['duration']}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 💡 Tailored Word Recommendations (Agent 3)")
        for rec in recs:
            c_r1, c_r2 = st.columns([8, 4])
            with c_r1:
                st.markdown(f"**{rec['word']}**: {rec['meaning']}")
            with c_r2:
                if st.button(f"➕ Add '{rec['word']}'", key=f"add_rec_{rec['word']}", use_container_width=True):
                    gen = ai.generate_vocabulary(rec['word'], rec['meaning'], rec['category'], st.session_state["custom_api_key"])
                    storage.add_word_to_storage(gen, user_id=current_user_id)
                    st.success(f"Added '{rec['word']}' to vocabulary!")
                    st.rerun()

    with c_agents:
        st.markdown("### 🔬 Multi-Agent Reasoning Trail")
        for log in agent_data["reasoning_trail"]:
            st.markdown(f"""
            <div style="background:#0F172A; border-left:3px solid #38BDF8; padding:10px 14px; margin-bottom:8px; border-radius:0 8px 8px 0; font-size:0.85rem;">
                <div style="color:#38BDF8; font-weight:700;">{log['agent']} — <span style="color:#10B981;">{log['status']}</span></div>
                <div style="color:#CBD5E1; margin-top:2px;">{log['detail']}</div>
            </div>
            """, unsafe_allow_html=True)


# =========================================================
# 8. 📝 AI QUIZ
# =========================================================
elif page == "📝 AI Quiz":
    st.markdown('<div class="main-header">📝 Dynamic AI Vocabulary Quiz</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Test your vocabulary retention with multiple question formats (Meaning, Synonym, Antonym, Fill in the Blank).</div>', unsafe_allow_html=True)

    quiz_state = st.session_state["quiz_state"]
    all_words_list = vocab_df.to_dict("records") if not vocab_df.empty else []

    if len(all_words_list) < 4:
        st.warning("⚠️ You need at least 4 words in your vocabulary to generate a multiple-choice quiz. Add more words in the **➕ Add Vocabulary** tab!")
    else:
        if not quiz_state["active"]:
            st.markdown("""
            <div style="background:linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border:1px solid #334155; border-radius:18px; padding:28px; text-align:center; max-width:650px; margin:20px auto;">
                <div style="font-size:3rem; margin-bottom:10px;">🏆</div>
                <h3 style="color:#F8FAFC;">5-Question Targeted Challenge</h3>
                <p style="color:#94A3B8; font-size:0.95rem;">
                    The Quiz Agent automatically prioritizes your high-risk words to solidify synaptic memory connections.
                </p>
            </div>
            """, unsafe_allow_html=True)

            q_type = st.selectbox("Question Format", ["Mixed Challenge", "Meaning Match", "Synonym", "Antonym", "Fill in the Blank"])

            if st.button("🚀 Start Quiz Now", type="primary", use_container_width=True):
                import random
                weak_pool = [w for w in all_words_list if w.get("word") in weak_words_list]
                other_pool = [w for w in all_words_list if w.get("word") not in weak_words_list]
                selected_words = (weak_pool + other_pool)[:5]
                random.shuffle(selected_words)

                questions = []
                for w in selected_words:
                    chosen_format = q_type if q_type != "Mixed Challenge" else random.choice(["Meaning Match", "Synonym", "Antonym", "Fill in the Blank"])
                    questions.append(ai.generate_quiz_question(w, all_words_list, chosen_format, st.session_state["custom_api_key"]))

                st.session_state["quiz_state"] = {
                    "active": True,
                    "score": 0,
                    "question_idx": 0,
                    "questions": questions,
                    "answered": False,
                    "selected_opt": None,
                    "question_type": q_type
                }
                st.rerun()

        else:
            q_idx = quiz_state["question_idx"]
            questions = quiz_state["questions"]

            if q_idx >= len(questions):
                final_score = quiz_state["score"]
                total_q = len(questions)
                pct = round((final_score / total_q) * 100)

                storage.log_quiz_result(current_user_id, quiz_state["question_type"], total_q, final_score)

                st.balloons()
                st.markdown(f"""
                <div style="background:linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border:2px solid #8B5CF6; border-radius:20px; padding:32px; text-align:center; margin:20px auto; max-width:650px;">
                    <div style="font-size:3.5rem;">🎉</div>
                    <h2 style="color:#A78BFA; font-weight:800;">Quiz Completed!</h2>
                    <div style="font-size:2.5rem; font-weight:800; color:#F8FAFC; margin:12px 0;">{final_score} / {total_q} ({pct}%)</div>
                    <p style="color:#CBD5E1; font-size:1rem;">
                        {'Incredible mastery! Your vocabulary recall is razor-sharp.' if pct >= 80 else 'Good effort! Review the flashcards to master the words you missed.'}
                    </p>
                </div>
                """, unsafe_allow_html=True)

                if st.button("🔄 Take Another Quiz", type="primary", use_container_width=True):
                    st.session_state["quiz_state"]["active"] = False
                    st.rerun()

            else:
                curr_q = questions[q_idx]
                st.progress((q_idx + 1) / len(questions), text=f"Question {q_idx + 1} of {len(questions)} ({curr_q.get('question_type', 'Meaning')})")

                st.markdown(f"""
                <div style="background:#1E293B; border:1px solid #334155; border-radius:16px; padding:22px; margin:16px 0;">
                    <div style="font-size:1.25rem; font-weight:700; color:#F8FAFC;">
                        {curr_q['question']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if not quiz_state["answered"]:
                    for i, opt in enumerate(curr_q["options"]):
                        if st.button(f"**{chr(65+i)}.** {opt}", key=f"q_opt_{i}", use_container_width=True):
                            quiz_state["answered"] = True
                            quiz_state["selected_opt"] = i
                            if i == curr_q["correct_index"]:
                                quiz_state["score"] += 1
                            st.rerun()
                else:
                    user_sel = quiz_state["selected_opt"]
                    correct_sel = curr_q["correct_index"]

                    for i, opt in enumerate(curr_q["options"]):
                        if i == correct_sel:
                            st.markdown(f"""
                            <div style="background:rgba(16,185,129,0.2); border:1px solid #10B981; padding:12px 16px; border-radius:10px; margin-bottom:8px; color:#34D399; font-weight:600;">
                                ✅ <strong>{chr(65+i)}.</strong> {opt} (Correct)
                            </div>
                            """, unsafe_allow_html=True)
                        elif i == user_sel and user_sel != correct_sel:
                            st.markdown(f"""
                            <div style="background:rgba(239,68,68,0.2); border:1px solid #EF4444; padding:12px 16px; border-radius:10px; margin-bottom:8px; color:#F87171; font-weight:600;">
                                ❌ <strong>{chr(65+i)}.</strong> {opt} (Your Answer)
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div style="background:#1E293B; border:1px solid #334155; padding:12px 16px; border-radius:10px; margin-bottom:8px; color:#94A3B8;">
                                <strong>{chr(65+i)}.</strong> {opt}
                            </div>
                            """, unsafe_allow_html=True)

                    st.markdown(f"""
                    <div style="background:rgba(99,102,241,0.1); border-left:4px solid #6366F1; padding:14px; border-radius:0 10px 10px 0; margin:16px 0; color:#E2E8F0;">
                        {curr_q['explanation']}
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button("Next Question ➡️", type="primary", use_container_width=True):
                        quiz_state["question_idx"] += 1
                        quiz_state["answered"] = False
                        quiz_state["selected_opt"] = None
                        st.rerun()


# =========================================================
# 9. 🎴 FLASHCARDS MODE
# =========================================================
elif page == "🎴 Flashcards":
    st.markdown('<div class="main-header">🎴 Interactive Flashcard Mode</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Flip through your wordbook at your own pace with rapid recall memory hooks and audio pronunciation.</div>', unsafe_allow_html=True)

    if vocab_df.empty:
        st.info("No vocabulary words to display. Add words in the **➕ Add Vocabulary** tab!")
    else:
        fc_cats = ["All Categories"] + sorted(list(set(vocab_df["category"].dropna().unique())))
        fc_sel = st.selectbox("Filter Flashcards by Category", fc_cats)
        
        fc_df = vocab_df if fc_sel == "All Categories" else vocab_df[vocab_df["category"] == fc_sel]
        fc_words = fc_df.to_dict("records")
        total_fc = len(fc_words)

        if total_fc == 0:
            st.warning("No words in this category.")
        else:
            fc_idx = min(st.session_state["flashcard_idx"], total_fc - 1)
            card = fc_words[fc_idx]

            st.progress((fc_idx + 1) / total_fc, text=f"Card {fc_idx + 1} of {total_fc}")

            is_flipped = st.session_state["flashcard_revealed"]

            st.markdown(f"""
            <div class="flashcard-wrapper">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="flashcard-word">{card.get('word', '')}</span>
                    <div>
                        <span class="flashcard-meta">{card.get('part_of_speech', 'Word')}</span>
                        <span class="flashcard-meta" style="border-color:#F59E0B; color:#FBBF24;">{card.get('difficulty', 'Medium')}</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            if not is_flipped:
                st.markdown("""
                <div style="text-align:center; padding:30px 0 10px 0; color:#94A3B8; font-size:1.1rem; font-style:italic;">
                    🤔 Click 'Reveal Answer' to view the definition, mnemonic, and Telugu notes...
                </div>
                </div>
                """, unsafe_allow_html=True)
                utils.render_voice_button(card.get('word', ''), label=f"🔊 Listen '{card.get('word', '')}'")

                if st.button("👀 Reveal Answer (Flip Card)", type="primary", use_container_width=True):
                    st.session_state["flashcard_revealed"] = True
                    st.rerun()

            else:
                st.markdown(f"""
                <div style="margin-top:16px;">
                    <div style="font-size:1.25rem; font-weight:700; color:#F8FAFC; margin-bottom:6px;">
                        📖 {card.get('meaning', '')}
                    </div>
                    <div style="color:#CBD5E1; font-size:0.95rem; margin-bottom:12px;">
                        {card.get('explanation', '')}
                    </div>
                    {f'<div class="flashcard-telugu">🇮🇳 <strong>Telugu Meaning:</strong> {card.get("telugu_explanation")}</div>' if card.get("telugu_explanation") else ''}
                    <div class="flashcard-mnemonic">
                        💡 <strong>Mnemonic:</strong> {card.get('mnemonic', '')}
                    </div>
                    <div class="flashcard-example">
                        📝 <strong>Example:</strong> "{card.get('example', '')}"
                    </div>
                </div>
                </div>
                """, unsafe_allow_html=True)
                utils.render_voice_button(card.get('word', ''), label=f"🔊 Listen '{card.get('word', '')}'")

                if st.button("🔄 Flip Back to Front", use_container_width=True):
                    st.session_state["flashcard_revealed"] = False
                    st.rerun()

            nav_c1, nav_c2 = st.columns(2)
            with nav_c1:
                if st.button("⬅️ Previous Card", disabled=(fc_idx == 0), use_container_width=True):
                    st.session_state["flashcard_idx"] = max(0, fc_idx - 1)
                    st.session_state["flashcard_revealed"] = False
                    st.rerun()
            with nav_c2:
                if st.button("Next Card ➡️", disabled=(fc_idx >= total_fc - 1), use_container_width=True):
                    st.session_state["flashcard_idx"] = min(total_fc - 1, fc_idx + 1)
                    st.session_state["flashcard_revealed"] = False
                    st.rerun()


# =========================================================
# 10. 💬 ENGLISH CONVERSATION PARTNER
# =========================================================
elif page == "💬 English Conversation":
    st.markdown('<div class="main-header">💬 English Conversation Roleplay Partner</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Practice spoken English dialogues. Receive instant feedback on Vocabulary, Grammar, and Fluency.</div>', unsafe_allow_html=True)

    c_top1, c_top2 = st.columns([4, 8])
    with c_top1:
        topic_choice = st.selectbox(
            "Conversation Topic",
            ["Job Interview", "College & Academics", "Travel", "Technology", "Daily Life", "Business & Strategy", "Self Introduction"]
        )
    with c_top2:
        st.markdown(f"**Current Goal:** `{user_settings.get('goal', 'General')}` | **Target Fluency:** `85%+`")

    # Display dialogue history
    for msg in st.session_state["conversation_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    conv_input = st.chat_input("Speak or type your response in English...")
    if conv_input:
        st.session_state["conversation_messages"].append({"role": "user", "content": conv_input})
        with st.chat_message("user"):
            st.markdown(conv_input)

        with st.chat_message("assistant"):
            with st.spinner("AI Partner analyzing dialogue and generating feedback..."):
                eval_res = voice.evaluate_conversation(
                    topic=topic_choice,
                    user_text=conv_input,
                    dialogue_history=st.session_state["conversation_messages"],
                    api_key=st.session_state["custom_api_key"]
                )

                st.markdown(eval_res["ai_response"])
                st.session_state["conversation_messages"].append({"role": "assistant", "content": eval_res["ai_response"]})

                # Log to storage
                storage.log_conversation_result(
                    user_id=current_user_id,
                    topic=topic_choice,
                    user_message=conv_input,
                    ai_response=eval_res["ai_response"],
                    vocab_score=eval_res.get("vocab_score", 80),
                    grammar_score=eval_res.get("grammar_score", 85),
                    fluency_score=eval_res.get("fluency_score", 82),
                    improved_words=eval_res.get("improved_words", "")
                )

                # Show Score Card
                st.markdown(f"""
                <div style="background:#1E293B; border:1px solid #334155; border-radius:14px; padding:14px; margin-top:10px;">
                    <div style="display:flex; justify-content:space-around; text-align:center;">
                        <div><strong style="color:#818CF8;">Vocab Score</strong><br><span style="font-size:1.3rem; font-weight:800;">{eval_res.get('vocab_score', 80)}%</span></div>
                        <div><strong style="color:#34D399;">Grammar</strong><br><span style="font-size:1.3rem; font-weight:800;">{eval_res.get('grammar_score', 85)}%</span></div>
                        <div><strong style="color:#FBBF24;">Fluency</strong><br><span style="font-size:1.3rem; font-weight:800;">{eval_res.get('fluency_score', 82)}%</span></div>
                    </div>
                    <div style="margin-top:8px; font-size:0.85rem; color:#CBD5E1;">
                        💡 <strong>Vocabulary to enrich:</strong> <code>{eval_res.get('improved_words', '')}</code>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                utils.render_voice_button(eval_res["ai_response"], label="🔊 Listen to AI Partner")


# =========================================================
# 11. 📊 ANALYTICS
# =========================================================
elif page == "📊 Analytics":
    st.markdown('<div class="main-header">📊 Learning Analytics & Mastery Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Comprehensive Matplotlib charts tracking your learning curve, retention accuracy, conversation trends, and weak words.</div>', unsafe_allow_html=True)

    grid1_c1, grid1_c2 = st.columns(2)
    with grid1_c1:
        fig1 = analytics.plot_learning_progress(vocab_df, history_df)
        st.pyplot(fig1)
    with grid1_c2:
        fig2 = analytics.plot_daily_reviews(history_df, days=7)
        st.pyplot(fig2)

    grid2_c1, grid2_c2 = st.columns(2)
    with grid2_c1:
        fig3 = analytics.plot_response_distribution(history_df)
        st.pyplot(fig3)
    with grid2_c2:
        fig4 = analytics.plot_srs_stages(vocab_df)
        st.pyplot(fig4)

    grid3_c1, grid3_c2 = st.columns(2)
    with grid3_c1:
        schedule = heap_mgr.get_upcoming_schedule(7, date.today())
        fig5 = analytics.plot_upcoming_forecast(schedule)
        st.pyplot(fig5)
    with grid3_c2:
        fig6 = analytics.plot_conversation_scores(conv_history_df)
        st.pyplot(fig6)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### ⚠️ Ranked Weak Words Diagnostic Table")
    weak_table_df = analytics.get_weak_words_dataframe(vocab_df, history_df)
    st.dataframe(weak_table_df, use_container_width=True, hide_index=True)


# =========================================================
# 12. 🏆 ACHIEVEMENTS & GAMIFICATION
# =========================================================
elif page == "🏆 Achievements":
    st.markdown('<div class="main-header">🏆 Achievements & Gamification</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Track your milestones, unlock learning badges, and progress through vocabulary mastery tiers.</div>', unsafe_allow_html=True)

    st.markdown(f"### Current Level: **{learner_level}** ({level_pct}%)")
    st.progress(level_pct / 100.0)
    st.caption(f"Next Tier: {next_level_tier}")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 🎖️ Milestone Badges")

    badges = utils.get_user_badges(total_words, total_reviews, streak_days, mature_words_count, total_quizzes)
    b_cols = st.columns(2)

    for i, b in enumerate(badges):
        with b_cols[i % 2]:
            opacity = "1.0" if b["unlocked"] else "0.55"
            border_color = "#F59E0B" if b["unlocked"] else "#334155"
            status_tag = "✅ Unlocked" if b["unlocked"] else "🔒 In Progress"
            
            st.markdown(f"""
            <div style="background:#1E293B; border:1px solid {border_color}; opacity:{opacity}; border-radius:14px; padding:16px; margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div style="font-size:1.1rem; font-weight:800; color:{'#FBBF24' if b['unlocked'] else '#94A3B8'};">
                        {b['name']}
                    </div>
                    <span style="font-size:0.75rem; font-weight:700; color:{'#10B981' if b['unlocked'] else '#94A3B8'};">{status_tag}</span>
                </div>
                <div style="color:#CBD5E1; font-size:0.88rem; margin:6px 0;">{b['description']}</div>
                <div style="color:#818CF8; font-size:0.78rem; font-weight:600;">{b['progress']}</div>
            </div>
            """, unsafe_allow_html=True)


# =========================================================
# 13. 🔍 SEARCH
# =========================================================
elif page == "🔍 Search":
    st.markdown('<div class="main-header">🔍 Vocabulary Search & Review History</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Search by word, meaning, category, or difficulty to view detailed timeline logs and memory profiles.</div>', unsafe_allow_html=True)

    if vocab_df.empty:
        st.info("No vocabulary words to search.")
    else:
        sc1, sc2, sc3 = st.columns([6, 3, 3])
        with sc1:
            q_search = st.text_input("🔎 Search query", placeholder="e.g. Ephemeral, Meticulous, academic...").strip().lower()
        with sc2:
            sc_cat = st.selectbox("Filter Category", ["All Categories"] + sorted(list(set(vocab_df["category"].dropna().unique()))))
        with sc3:
            sc_diff = st.selectbox("Filter Difficulty", ["All Difficulties", "Easy", "Medium", "Hard"])

        res_df = vocab_df.copy()
        if q_search:
            res_df = res_df[
                res_df["word"].str.lower().str.contains(q_search) |
                res_df["meaning"].str.lower().str.contains(q_search) |
                res_df["mnemonic"].str.lower().str.contains(q_search) |
                res_df["category"].str.lower().str.contains(q_search)
            ]
        if sc_cat != "All Categories":
            res_df = res_df[res_df["category"] == sc_cat]
        if sc_diff != "All Difficulties":
            res_df = res_df[res_df["difficulty"] == sc_diff]

        st.caption(f"Found {len(res_df)} matching words")

        for _, w_row in res_df.iterrows():
            w_text = w_row.get("word", "")
            w_id = w_row.get("id", "")

            with st.expander(f"**{w_text}** — `{w_row.get('difficulty', 'Medium')}` | {w_row.get('category', 'General')}"):
                c1, c2 = st.columns([7, 5])
                with c1:
                    st.markdown(f"**Meaning:** {w_row.get('meaning', '')}")
                    if w_row.get('telugu_explanation'):
                        st.markdown(f"**🇮🇳 Telugu Meaning:** *{w_row.get('telugu_explanation')}*")
                    st.markdown(f"💡 **Mnemonic:** `{w_row.get('mnemonic', '')}`")
                    st.markdown(f"📝 **Example:** *\"{w_row.get('example', '')}\"*")
                    st.markdown(f"**Synonyms:** {w_row.get('synonyms', '')} | **Antonyms:** {w_row.get('antonyms', '')}")
                    utils.render_voice_button(w_text, label=f"🔊 Listen '{w_text}'")

                with c2:
                    st.markdown(f"""
                    <div style="background:#1E293B; border:1px solid #334155; border-radius:10px; padding:10px; font-size:0.82rem;">
                        <div><strong>Mastery Stage:</strong> <code>{w_row.get('mastery', 'Learning')}</code></div>
                        <div><strong>SRS Interval:</strong> <code>{w_row.get('interval', 1)} days</code></div>
                        <div><strong>Ease Factor:</strong> <code>{w_row.get('ease_factor', 2.5)}</code></div>
                        <div><strong>Next Review:</strong> <code>{w_row.get('next_review_date', '')}</code></div>
                    </div>
                    """, unsafe_allow_html=True)

                    if not history_df.empty and "word" in history_df.columns:
                        w_logs = history_df[history_df["word"].str.lower() == w_text.lower()]
                        if not w_logs.empty:
                            st.markdown("##### 📜 Review History:")
                            for _, l in w_logs.tail(3).iterrows():
                                rating_emoji = "🟢" if l["rating"] == "easy" else ("🟡" if l["rating"] == "medium" else "🔴")
                                st.caption(f"{rating_emoji} `{l['timestamp']}`: Rated **{l['rating'].upper()}** (interval: {l['interval_before']}d ➔ {l['interval_after']}d)")


# =========================================================
# 14. ⚙️ SETTINGS & ONBOARDING
# =========================================================
elif page == "⚙️ Settings":
    st.markdown('<div class="main-header">⚙️ Settings & Learning Preferences</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Configure your target goals, learning level, daily time commitment, audio voice preferences, and OpenAI API key.</div>', unsafe_allow_html=True)

    set_col1, set_col2 = st.columns(2)

    with set_col1:
        st.markdown("### 🎯 Learning Goal & Level")
        goals_list = ["Improve English", "College exams", "Job interviews", "Competitive exams", "IELTS", "Communication skills", "General vocabulary"]
        curr_goal = user_settings.get("goal", "Job interviews")
        new_goal = st.selectbox("Primary Learning Goal", goals_list, index=goals_list.index(curr_goal) if curr_goal in goals_list else 2)

        levels_list = ["Beginner", "Intermediate", "Advanced"]
        curr_lvl = user_settings.get("level", "Intermediate")
        new_lvl = st.selectbox("Current Proficiency Level", levels_list, index=levels_list.index(curr_lvl) if curr_lvl in levels_list else 1)

        new_daily = st.slider("Daily Review Target (Words)", min_value=3, max_value=20, value=int(user_settings.get("daily_goal_words", 5)))
        new_minutes = st.select_slider("Daily Study Commitment (Minutes)", options=[5, 10, 15, 30, 60], value=int(user_settings.get("daily_minutes_target", 15)))

        st.markdown("### 🔊 Audio Voice Settings")
        auto_voice_val = st.checkbox("Enable Automatic Speech Audio Playback", value=bool(user_settings.get("auto_voice", True)))

        if st.button("💾 Save Learning Preferences", type="primary"):
            storage.save_user_settings(current_user_id, {
                "goal": new_goal,
                "level": new_lvl,
                "daily_goal_words": new_daily,
                "daily_minutes_target": new_minutes,
                "demo_mode": user_settings.get("demo_mode", False),
                "auto_voice": auto_voice_val
            })
            st.success("Preferences updated!")
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🔑 OpenAI API Configuration")
        api_input = st.text_input(
            "OpenAI API Key",
            value=st.session_state.get("custom_api_key", ""),
            type="password",
            placeholder="sk-...",
            help="Stored securely in your active session. Leave blank to run in offline Demo Mode."
        )
        if st.button("💾 Save API Key"):
            st.session_state["custom_api_key"] = api_input
            st.success("API Key updated for current session!")
            st.rerun()

        st.markdown("""
        <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:14px; margin-top:14px; font-size:0.85rem; color:#94A3B8;">
            <strong>🧪 Hackathon Demo Mode:</strong> If no API key is provided, the application runs with intelligent heuristics and pre-configured responses seamlessly.
        </div>
        """, unsafe_allow_html=True)

    with set_col2:
        st.markdown("### 📥 Export Your Data")
        e_c1, e_c2, e_c3 = st.columns(3)
        with e_c1:
            csv_data = vocab_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📄 Vocab CSV",
                data=csv_data,
                file_name=f"vocabulary_{date.today().isoformat()}.csv",
                mime="text/csv",
                use_container_width=True
            )
        with e_c2:
            hist_csv = history_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📜 Review CSV",
                data=hist_csv,
                file_name=f"reviews_{date.today().isoformat()}.csv",
                mime="text/csv",
                use_container_width=True
            )
        with e_c3:
            md_content = utils.export_vocabulary_markdown(vocab_df, current_user_name).encode('utf-8')
            st.download_button(
                label="📖 Learning Report",
                data=md_content,
                file_name=f"learning_report_{date.today().isoformat()}.md",
                mime="text/markdown",
                use_container_width=True
            )

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🔄 Reset Account Data")
        st.markdown("Re-seed your wordbook with the 10 curated GRE/SAT words, mnemonics, and review history.")
        if st.button("🔄 Reset My Words to Curated Sample Data"):
            storage.reset_user_data(current_user_id)
            st.session_state["heap_manager"].build_heap(storage.load_vocabulary(current_user_id))
            st.session_state["review_index"] = 0
            st.success("Reset vocabulary and history to sample data!")
            st.rerun()
