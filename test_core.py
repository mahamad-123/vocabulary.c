"""
Comprehensive Test Suite for Smart Vocabulary Trainer.
Tests Spaced Repetition (SM-2), Min-Heap Priority Queue, Agentic AI 6-Agent Loop,
Voice Intent Routing, English Conversation Evaluation, Telugu Mnemonics, Storage Persistence, and Analytics.
"""

import os
import uuid
import pandas as pd
from datetime import date, datetime

from core import storage
from core import auth
from core import spaced_repetition as srs
from core.heap_manager import VocabHeapManager
from core import ai
from core import agent
from core import voice
from core import analytics
from core import utils


def test_storage():
    print("Testing Storage & Schema Seeding...")
    storage.ensure_data_files()
    df = storage.load_vocabulary("u-demo")
    assert not df.empty, "Vocabulary seed should not be empty"
    assert "word" in df.columns, "Vocabulary must contain 'word' column"
    assert "telugu_explanation" in df.columns, "Vocabulary must contain 'telugu_explanation'"
    assert "mnemonic" in df.columns, "Vocabulary must contain 'mnemonic'"

    conv_df = storage.load_conversation_history("u-demo")
    assert not conv_df.empty, "Conversation history seed should not be empty"
    print("[PASS] Storage & Schema verified!")


def test_auth():
    print("Testing Authentication...")
    auth.ensure_users_file()
    ok, msg, u = auth.authenticate_user("demo_user", "demo123")
    assert ok, f"Demo login failed: {msg}"
    assert u["username"] == "demo_user"

    uname = f"user_{uuid.uuid4().hex[:8]}"
    ok_reg, msg_reg, u_reg = auth.register_user(uname, "Test Name", f"{uname}@test.com", "pass123")
    assert ok_reg, f"Registration failed: {msg_reg}"
    print("[PASS] Authentication & Multi-Account tests passed!")


def test_srs():
    print("Testing Spaced Repetition (SM-2)...")
    inv, ease, rc, nxt, stage = srs.calculate_next_review(1, 2.5, 1, "easy", date.today())
    assert inv >= 2, "Easy rating should expand interval by 2x"
    assert ease >= 2.5, "Easy rating should boost ease factor"

    inv_h, ease_h, rc_h, nxt_h, stage_h = srs.calculate_next_review(10, 2.5, 3, "hard", date.today())
    assert inv_h == 1, "Hard rating should reset interval to 1 day"
    assert ease_h < 2.5, "Hard rating should decrease ease factor"
    print("[PASS] Spaced Repetition engine passed!")


def test_heap():
    print("Testing Min-Heap Priority Queue (heapq)...")
    mgr = VocabHeapManager()
    sample_df = pd.DataFrame([
        {"id": "1", "word": "LateWord", "next_review_date": "2026-08-30", "interval": 10, "ease_factor": 2.5},
        {"id": "2", "word": "DueToday", "next_review_date": date.today().isoformat(), "interval": 1, "ease_factor": 2.5},
        {"id": "3", "word": "Overdue", "next_review_date": "2026-08-01", "interval": 1, "ease_factor": 2.2},
    ])
    mgr.build_heap(sample_df)
    earliest = mgr.peek_earliest()
    assert earliest["word"] == "Overdue", f"Earliest word must be Overdue, got {earliest['word']}"
    
    due = mgr.get_due_words(date.today())
    assert len(due) == 2, f"Expected 2 due words, got {len(due)}"
    assert due[0]["word"] == "Overdue"
    print("[PASS] Min-Heap priority scheduling passed!")


def test_voice_engine():
    print("Testing Voice Command Intent Routing & Conversation Evaluation...")
    intent1, params1 = voice.classify_intent("What does Ephemeral mean?")
    assert intent1 in ["DEFINE_WORD", "TEACH_WORD"], f"Unexpected intent: {intent1}"
    assert params1.get("target_word") == "Ephemeral"

    intent2, params2 = voice.classify_intent("Test me on difficult words")
    assert intent2 == "START_QUIZ"

    intent3, params3 = voice.classify_intent("Let's practice job interview conversation")
    assert intent3 == "START_CONVERSATION"

    # Test conversation evaluation
    conv_eval = voice.evaluate_conversation("Job Interview", "I am very meticulous and articulate.", [])
    assert "ai_response" in conv_eval
    assert "vocab_score" in conv_eval and conv_eval["vocab_score"] > 0
    assert "grammar_score" in conv_eval and conv_eval["grammar_score"] > 0

    # Test voice quiz answer evaluation
    quiz_eval = voice.evaluate_voice_quiz_answer("Ephemeral", "Lasting for a short time", "It means lasting for only a short fleeting moment")
    assert quiz_eval["is_correct"] is True
    print("[PASS] Voice Intent Routing & Conversation Evaluation passed!")


def test_agent_and_tools():
    print("Testing 6-Agent AI Learning System & Tools...")
    vocab_df = storage.load_vocabulary("u-demo")
    hist_df = storage.load_history("u-demo")
    settings = storage.get_user_settings("u-demo")

    user_data = {
        "vocab_df": vocab_df,
        "history_df": hist_df,
        "settings": settings,
        "due_count": 3,
        "streak": 5
    }

    result = agent.run_learning_agent(user_data)
    assert "analysis" in result
    assert "study_plan" in result
    assert len(result["reasoning_trail"]) == 6

    # Test LearningToolsRegistry
    stats = agent.LearningToolsRegistry.get_learning_statistics("u-demo")
    assert "total_words" in stats
    assert "accuracy_pct" in stats
    print("[PASS] 6-Agent Decision Engine & Tools passed!")


def test_analytics_and_charts():
    print("Testing Matplotlib Visualizations...")
    vocab_df = storage.load_vocabulary("u-demo")
    hist_df = storage.load_history("u-demo")
    conv_df = storage.load_conversation_history("u-demo")

    fig1 = analytics.plot_learning_progress(vocab_df, hist_df)
    assert fig1 is not None

    fig2 = analytics.plot_daily_reviews(hist_df, days=7)
    assert fig2 is not None

    fig3 = analytics.plot_response_distribution(hist_df)
    assert fig3 is not None

    fig4 = analytics.plot_srs_stages(vocab_df)
    assert fig4 is not None

    fig6 = analytics.plot_conversation_scores(conv_df)
    assert fig6 is not None

    weak_df = analytics.get_weak_words_dataframe(vocab_df, hist_df)
    assert not weak_df.empty, "Weak words table should not be empty"
    print("[PASS] Visual Analytics & Conversation Trends passed!")


if __name__ == "__main__":
    test_storage()
    test_auth()
    test_srs()
    test_heap()
    test_voice_engine()
    test_agent_and_tools()
    test_analytics_and_charts()
    print("\n[SUCCESS] ALL UNIT & INTEGRATION TESTS PASSED SUCCESSFULLY!")
