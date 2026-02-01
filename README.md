# WBCS MCQ Examiner

Backend-driven MCQ-only examiner application for WBCS Prelims.

## Setup

1.  **Create a virtual environment**:
    ```bash
    python -m venv venv
    # On Windows:
    venv\Scripts\activate
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Using Docker (Recommended)

1.  **Run the application**:
    ```bash
    docker-compose up --build
    ```
    The API will be available at `http://localhost:8000`.

2.  **Ingest Data**:
    ```bash
    # Copy your pdf to the project directory first
    docker-compose exec web python ingest.py "your_book.pdf" "Subject Name"
    ```

### Local Setup (Manual)

1.  **Create a virtual environment**:
    ```bash
    python -m venv venv
    # On Windows:
    venv\Scripts\activate
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Ingest Data**:
    ```bash
    python ingest.py "path/to/book.pdf" "Subject Name"
    ```

4.  **Run the Server**:
    ```bash
    uvicorn main:app --reload
    ```

