# FastAPI Backend

## Setup

1. Create a virtual environment:

   python3 -m venv .venv

2. Activate it:

   source .venv/bin/activate

3. Install dependencies:

   pip install -r requirements.txt

## Run

From the `backend` folder:

uvicorn app.main:app --reload

## Endpoints

- GET / -> basic welcome message
- GET /health -> health check status
