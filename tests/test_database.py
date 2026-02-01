from models import Subject, Topic, SourceChunk, MCQ

def test_create_subject(db_session):
    subject = Subject(name="History")
    db_session.add(subject)
    db_session.commit()
    
    retrieved = db_session.query(Subject).filter(Subject.name == "History").first()
    assert retrieved is not None
    assert retrieved.name == "History"

def test_create_topic_relationship(db_session):
    subject = Subject(name="Science")
    topic = Topic(name="Physics", subject=subject)
    db_session.add(subject)
    db_session.add(topic)
    db_session.commit()
    
    retrieved_topic = db_session.query(Topic).filter(Topic.name == "Physics").first()
    assert retrieved_topic.subject.name == "Science"
