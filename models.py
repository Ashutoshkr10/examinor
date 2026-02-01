from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base

class Subject(Base):
    __tablename__ = "subjects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True)
    
    topics = relationship("Topic", back_populates="subject")

class Topic(Base):
    __tablename__ = "topics"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"))
    
    subject = relationship("Subject", back_populates="topics")
    mcqs = relationship("MCQ", back_populates="topic")

class SourceChunk(Base):
    __tablename__ = "source_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text)
    metadata_info = Column(JSON) # Stores subject, topic, source file info
    embedding_id = Column(Integer, index=True, nullable=True) # ID in FAISS index

class MCQ(Base):
    __tablename__ = "mcqs"
    
    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text)
    options = Column(JSON) # List of options with explanations
    correct_option_index = Column(Integer)
    type = Column(String(50)) # Direct, Statement, Assertion-Reason, Negative
    topic_id = Column(Integer, ForeignKey("topics.id"))
    
    topic = relationship("Topic", back_populates="mcqs")
    responses = relationship("Response", back_populates="mcq")

class Attempt(Base):
    __tablename__ = "attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    start_time = Column(String(50)) # ISO Format
    end_time = Column(String(50), nullable=True)
    
    responses = relationship("Response", back_populates="attempt")

class Response(Base):
    __tablename__ = "responses"
    
    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("attempts.id"))
    mcq_id = Column(Integer, ForeignKey("mcqs.id"))
    selected_option_index = Column(Integer)
    is_correct = Column(Integer) # 0 or 1
    
    attempt = relationship("Attempt", back_populates="responses")
    mcq = relationship("MCQ", back_populates="responses")
