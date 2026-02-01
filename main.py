from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
import models
from database import engine, get_db
from exam_engine import ExamEngine
import schemas
from typing import Dict

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="WBCS MCQ Examiner")

# In-memory storage for attempt MCQ IDs (in production, use Redis or database)
attempt_mcq_store: Dict[int, list] = {}

@app.get("/")
def health_check():
    return {"status": "ok", "message": "WBCS MCQ Examiner API is running"}

@app.get("/db-test")
def test_db_connection(db: Session = Depends(get_db)):
    try:
        # Try to execute a simple query
        db.execute(text("SELECT 1"))
        return {"status": "connected", "message": "Database connection successful"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")


# ============================================================================
# Exam Engine Endpoints
# ============================================================================

@app.post("/attempt/start", response_model=schemas.AttemptStartResponse)
def start_attempt(
    request: schemas.AttemptStartRequest,
    db: Session = Depends(get_db)
):
    """
    Start a new exam attempt.
    
    - Randomly selects MCQs based on filters
    - Creates attempt record
    - Returns attempt ID and metadata
    """
    try:
        engine = ExamEngine(db)
        result = engine.start_attempt(
            subject_id=request.subject_id,
            num_questions=request.num_questions,
            topic_ids=request.topic_ids
        )
        
        # Store MCQ IDs for this attempt
        attempt_mcq_store[result["attempt_id"]] = result["mcq_ids"]
        
        return schemas.AttemptStartResponse(
            attempt_id=result["attempt_id"],
            total_questions=result["total_questions"],
            start_time=result["start_time"],
            message="Exam started. Use GET /mcq/next to fetch questions."
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start attempt: {str(e)}")


@app.get("/mcq/next", response_model=schemas.MCQNextResponse)
def get_next_mcq(attempt_id: int, db: Session = Depends(get_db)):
    """
    Get the next unanswered MCQ in the attempt.
    
    - Returns question WITHOUT correct answer or explanations
    - Returns 404 if all questions answered
    """
    try:
        # Get MCQ IDs for this attempt
        if attempt_id not in attempt_mcq_store:
            raise HTTPException(status_code=404, detail="Attempt not found or expired")
        
        mcq_ids = attempt_mcq_store[attempt_id]
        
        engine = ExamEngine(db)
        result = engine.get_next_mcq(attempt_id, mcq_ids)
        
        if result is None:
            raise HTTPException(
                status_code=404, 
                detail="All questions answered. Use GET /attempt/summary to view results."
            )
        
        return schemas.MCQNextResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch next MCQ: {str(e)}")


@app.post("/mcq/submit", response_model=schemas.MCQSubmitResponse)
def submit_answer(
    request: schemas.MCQSubmitRequest,
    db: Session = Depends(get_db)
):
    """
    Submit an answer for a question.
    
    - Evaluates correctness
    - Stores response
    - Returns immediate feedback with explanations
    - NO AI CALLS - all explanations pre-stored
    """
    try:
        engine = ExamEngine(db)
        result = engine.submit_answer(
            attempt_id=request.attempt_id,
            mcq_id=request.mcq_id,
            selected_option_index=request.selected_option_index
        )
        
        return schemas.MCQSubmitResponse(
            is_correct=result["is_correct"],
            correct_option_index=result["correct_option_index"],
            explanation=schemas.MCQExplanation(**result["explanation"])
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit answer: {str(e)}")


@app.get("/attempt/summary", response_model=schemas.AttemptSummaryResponse)
def get_attempt_summary(attempt_id: int, db: Session = Depends(get_db)):
    """
    Get comprehensive summary of an attempt.
    
    - Overall accuracy
    - Topic-wise performance
    - All responses with correctness
    - Marks attempt as ended
    """
    try:
        engine = ExamEngine(db)
        result = engine.get_attempt_summary(attempt_id)
        
        return schemas.AttemptSummaryResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get summary: {str(e)}")

