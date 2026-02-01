# WBCS MCQ Examiner App — Project Planning (MVP)

## 1. Project Overview

**Goal**  
Build a backend-driven MCQ-only examiner application for WBCS Prelims that:
- Generates exam-grade MCQs from standard books
- Tests users strictly
- Explains why each option is correct or incorrect
- Tracks topic-wise weaknesses

This is **not** a chatbot or tutoring system.
It is an **exam simulation + evaluation engine**.

---

## 2. MVP Scope (Frozen)

### IN-SCOPE
- MCQ-only (no mains, no descriptive answers)
- Subjects: Start with a pdf
- Question types:
  1. Direct concept MCQs
  2. Statement-based MCQs
  3. Assertion–Reason
  4. Negative / elimination-based
- One-question-at-a-time exam flow
- Strict answer evaluation
- Explanation for **every option**
- Topic-wise performance analytics

### OUT-OF-SCOPE
- Mains answer writing
- Chat or tutoring mode
- Real-time MCQ generation during exam
- Interview prep
- Adaptive difficulty
- Mobile app

---

## 3. Tech Stack (Frozen)

### Backend
- Language: Python
- Framework: FastAPI
- LLM: OpenAI-compatible LLM
- Vector DB: FAISS
- Relational DB: MySQL (8.0)
- ORM: SQLAlchemy

### Frontend
- Thin client (React / Next.js)
- No AI logic on frontend

### Deployment
- Local development only (MVP)
- Single backend service

---

## 4. System Architecture (High Level)
Standard Books (PDF)
↓
Source Ingestion & Chunking
↓
Embeddings + FAISS Index
↓
MCQ Generation (Batch)
↓
MCQ Database
↓
MCQ Exam Engine (API)
↓
Evaluation + Analytics


NotebookLM is NOT used.
System is fully independent using custom RAG.

---

## 5. Core Backend Modules

### 1. Source Ingestion
- Convert PDFs to clean text
- Remove headers, footers, page numbers
- Chunk text into 300–500 word segments
- Attach metadata: subject, topic, source

### 2. Embedding & Indexing
- Generate embeddings for chunks
- Store in FAISS index
- Maintain chunk lookup table

### 3. Retrieval (RAG Core)
- Retrieve top-K relevant chunks for a topic
- Used for MCQ generation and explanations

### 4. MCQ Generation (Batch)
- Generate WBCS-style MCQs using LLM
- Ensure:
  - One correct option
  - Clear, unambiguous wording
  - Explanation for every option
- Store MCQs in relational DB

### 5. MCQ Exam Engine
- Serve MCQs to users
- Randomize order
- Track attempts and responses

### 6. Evaluation Module
- Compare user answer with correct option
- Return correctness and explanation
- No AI calls during live exam session

### 7. Analytics Module
- Accuracy %
- Topic-wise performance
- MCQ-type-wise performance
- Identify repeated mistakes

---

## 6. Data Entities

### Core Tables
- Subject
- Topic
- SourceChunk
- MCQ
- Attempt
- Response

### Relationships
- Subject → Topics
- Topic → MCQs
- Attempt → Responses
- MCQ → Responses

---

## 7. API Endpoints (MVP)



POST /attempt/start
GET /mcq/next
POST /mcq/submit
GET /attempt/summary
GET /analytics/overview


No additional endpoints in MVP.

---

## 8. Implementation Order (Strict)

### Phase 1: Foundation
1. Project skeleton (FastAPI)
2. Database schema (SQLite + SQLAlchemy)
3. Source ingestion script (1 book only)

### Phase 2: RAG Core
4. Embedding generation
5. FAISS index creation
6. Retrieval module

### Phase 3: MCQ Creation
7. Batch MCQ generation
8. MCQ validation and storage

### Phase 4: Exam Engine
9. MCQ serving logic
10. Answer evaluation logic

### Phase 5: Analytics
11. Performance tracking
12. Summary & weakness reports

---

## 9. Quality Rules (Non-Negotiable)

- No hallucinated facts
- All MCQs must be source-grounded
- Every option must have an explanation
- Exam flow must block hints or help
- System must feel strict and exam-like

---

## 10. Definition of Done (MVP)

The MVP is complete when:
- 50–100 MCQs can be attempted end-to-end
- Each incorrect answer shows why it is wrong
- Topic-wise accuracy is visible
- No AI calls happen during live exam attempts

---

## 11. Guiding Principle

> This system is not built to teach.
> It is built to **expose weaknesses brutally and clearly**.

If the user feels uncomfortable, the system is working.

