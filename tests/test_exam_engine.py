"""
Comprehensive tests for the exam engine endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from main import app, attempt_mcq_store
from models import Subject, Topic, MCQ, Attempt, Response
import json


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_attempt_store():
    """Clear the in-memory attempt store before each test."""
    attempt_mcq_store.clear()
    yield
    attempt_mcq_store.clear()


def test_start_attempt_success(db_session):
    """Test starting an exam attempt successfully."""
    # Create test data
    subject = Subject(name="Test Subject")
    db_session.add(subject)
    db_session.commit()
    
    topic = Topic(name="Test Topic", subject_id=subject.id)
    db_session.add(topic)
    db_session.commit()
    
    # Create MCQs
    for i in range(5):
        mcq = MCQ(
            question_text=f"Test question {i+1}",
            options=[
                {"text": "Option A", "explanation": "Explanation A"},
                {"text": "Option B", "explanation": "Explanation B"},
                {"text": "Option C", "explanation": "Explanation C"},
                {"text": "Option D", "explanation": "Explanation D"}
            ],
            correct_option_index=0,
            type="Direct",
            topic_id=topic.id
        )
        db_session.add(mcq)
    db_session.commit()
    
    # Start attempt
    response = client.post("/attempt/start", json={
        "subject_id": subject.id,
        "num_questions": 3
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "attempt_id" in data
    assert data["total_questions"] == 3
    assert "start_time" in data


def test_get_next_mcq(db_session):
    """Test getting next MCQ in attempt."""
    # Create test data (similar to above)
    subject = Subject(name="Test Subject 2")
    db_session.add(subject)
    db_session.commit()
    
    topic = Topic(name="Test Topic 2", subject_id=subject.id)
    db_session.add(topic)
    db_session.commit()
    
    mcq = MCQ(
        question_text="Test question",
        options=[
            {"text": "A", "explanation": "Exp A"},
            {"text": "B", "explanation": "Exp B"},
            {"text": "C", "explanation": "Exp C"},
            {"text": "D", "explanation": "Exp D"}
        ],
        correct_option_index=1,
        type="Direct",
        topic_id=topic.id
    )
    db_session.add(mcq)
    db_session.commit()
    
    # Start attempt
    start_response = client.post("/attempt/start", json={
        "subject_id": subject.id,
        "num_questions": 1
    })
    attempt_id = start_response.json()["attempt_id"]
    
    # Get next MCQ
    response = client.get(f"/mcq/next?attempt_id={attempt_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert "mcq_id" in data
    assert "question_text" in data
    assert "options" in data
    assert len(data["options"]) == 4
    # Should NOT include correct answer or explanations
    assert "correct_option_index" not in data
    for opt in data["options"]:
        assert "explanation" not in opt


def test_submit_answer_correct(db_session):
    """Test submitting a correct answer."""
    # Setup
    subject = Subject(name="Test Subject 3")
    db_session.add(subject)
    db_session.commit()
    
    topic = Topic(name="Test Topic 3", subject_id=subject.id)
    db_session.add(topic)
    db_session.commit()
    
    mcq = MCQ(
        question_text="Test question",
        options=[
            {"text": "A", "explanation": "Exp A"},
            {"text": "B", "explanation": "Exp B - Correct"},
            {"text": "C", "explanation": "Exp C"},
            {"text": "D", "explanation": "Exp D"}
        ],
        correct_option_index=1,
        type="Direct",
        topic_id=topic.id
    )
    db_session.add(mcq)
    db_session.commit()
    
    # Start and get question
    start_response = client.post("/attempt/start", json={"subject_id": subject.id, "num_questions": 1})
    attempt_id = start_response.json()["attempt_id"]
    
    next_response = client.get(f"/mcq/next?attempt_id={attempt_id}")
    mcq_id = next_response.json()["mcq_id"]
    
    # Submit correct answer
    response = client.post("/mcq/submit", json={
        "attempt_id": attempt_id,
        "mcq_id": mcq_id,
        "selected_option_index": 1
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["is_correct"] is True
    assert data["correct_option_index"] == 1
    assert "explanation" in data
    assert "all_options" in data["explanation"]


def test_submit_answer_incorrect(db_session):
    """Test submitting an incorrect answer."""
    # Setup (similar to above)
    subject = Subject(name="Test Subject 4")
    db_session.add(subject)
    db_session.commit()
    
    topic = Topic(name="Test Topic 4", subject_id=subject.id)
    db_session.add(topic)
    db_session.commit()
    
    mcq = MCQ(
        question_text="Test question",
        options=[
            {"text": "A", "explanation": "Exp A"},
            {"text": "B", "explanation": "Exp B - Correct"},
            {"text": "C", "explanation": "Exp C"},
            {"text": "D", "explanation": "Exp D"}
        ],
        correct_option_index=1,
        type="Direct",
        topic_id=topic.id
    )
    db_session.add(mcq)
    db_session.commit()
    
    start_response = client.post("/attempt/start", json={"subject_id": subject.id, "num_questions": 1})
    attempt_id = start_response.json()["attempt_id"]
    
    next_response = client.get(f"/mcq/next?attempt_id={attempt_id}")
    mcq_id = next_response.json()["mcq_id"]
    
    # Submit wrong answer
    response = client.post("/mcq/submit", json={
        "attempt_id": attempt_id,
        "mcq_id": mcq_id,
        "selected_option_index": 0
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["is_correct"] is False
    assert data["correct_option_index"] == 1


def test_attempt_summary(db_session):
    """Test getting attempt summary."""
    # Setup
    subject = Subject(name="Test Subject 5")
    db_session.add(subject)
    db_session.commit()
    
    topic = Topic(name="Test Topic 5", subject_id=subject.id)
    db_session.add(topic)
    db_session.commit()
    
    # Create 3 MCQs
    for i in range(3):
        mcq = MCQ(
            question_text=f"Question {i+1}",
            options=[
                {"text": "A", "explanation": "Exp A"},
                {"text": "B", "explanation": "Exp B"},
                {"text": "C", "explanation": "Exp C"},
                {"text": "D", "explanation": "Exp D"}
            ],
            correct_option_index=0,
            type="Direct",
            topic_id=topic.id
        )
        db_session.add(mcq)
    db_session.commit()
    
    # Start attempt and answer all questions
    start_response = client.post("/attempt/start", json={"subject_id": subject.id, "num_questions": 3})
    attempt_id = start_response.json()["attempt_id"]
    
    for i in range(3):
        next_response = client.get(f"/mcq/next?attempt_id={attempt_id}")
        mcq_id = next_response.json()["mcq_id"]
        
        # Answer: first 2 correct, last 1 wrong
        selected = 0 if i < 2 else 1
        client.post("/mcq/submit", json={
            "attempt_id": attempt_id,
            "mcq_id": mcq_id,
            "selected_option_index": selected
        })
    
    # Get summary
    response = client.get(f"/attempt/summary?attempt_id={attempt_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["total_questions"] == 3
    assert data["correct_answers"] == 2
    assert data["accuracy"] == pytest.approx(66.7, 0.1)
    assert len(data["topic_wise_performance"]) > 0
    assert len(data["responses"]) == 3


def test_prevent_double_answer(db_session):
    """Test that answering same question twice is prevented."""
    # Setup
    subject = Subject(name="Test Subject 6")
    db_session.add(subject)
    db_session.commit()
    
    topic = Topic(name="Test Topic 6", subject_id=subject.id)
    db_session.add(topic)
    db_session.commit()
    
    mcq = MCQ(
        question_text="Test question",
        options=[
            {"text": "A", "explanation": "Exp A"},
            {"text": "B", "explanation": "Exp B"},
            {"text": "C", "explanation": "Exp C"},
            {"text": "D", "explanation": "Exp D"}
        ],
        correct_option_index=0,
        type="Direct",
        topic_id=topic.id
    )
    db_session.add(mcq)
    db_session.commit()
    
    start_response = client.post("/attempt/start", json={"subject_id": subject.id, "num_questions": 1})
    attempt_id = start_response.json()["attempt_id"]
    
    next_response = client.get(f"/mcq/next?attempt_id={attempt_id}")
    mcq_id = next_response.json()["mcq_id"]
    
    # First submission - should succeed
    response1 = client.post("/mcq/submit", json={
        "attempt_id": attempt_id,
        "mcq_id": mcq_id,
        "selected_option_index": 0
    })
    assert response1.status_code == 200
    
    # Second submission - should fail
    response2 = client.post("/mcq/submit", json={
        "attempt_id": attempt_id,
        "mcq_id": mcq_id,
        "selected_option_index": 1
    })
    assert response2.status_code == 400
    assert "already been answered" in response2.json()["detail"]
