from unittest.mock import MagicMock, patch
from ingest import ingest_pdf
from models import Subject, SourceChunk

def test_ingest_pdf_mocked(db_session):
    # Mock the PdfReader to avoid needing a real file
    with patch("ingest.PdfReader") as MockPdfReader, \
         patch("ingest.os.path.exists", return_value=True), \
         patch("ingest.SessionLocal", return_value=db_session):
        
        # Setup mock PDF content
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "This is a sample text for testing ingestion. " * 50
        
        mock_reader = MagicMock()
        mock_reader.pages = [mock_page]
        MockPdfReader.return_value = mock_reader
        
        # Run ingestion
        ingest_pdf("dummy.pdf", "Test Subject")
        
        # Verify Subject created
        subject = db_session.query(Subject).filter(Subject.name == "Test Subject").first()
        assert subject is not None
        
        # Verify Chunks created
        chunks = db_session.query(SourceChunk).all()
        assert len(chunks) > 0
        assert chunks[0].metadata_info["subject"] == "Test Subject"
