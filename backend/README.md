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

### Environment variables

Set these in `backend/.env` before starting the API:

- `OPENROUTER_API_KEY` (used by OpenRouter chat completions)
- `OPENROUTER_MODEL` (optional, defaults to `meta-llama/llama-3.3-70b-instruct:free`)
- `OPENROUTER_FALLBACK_MODELS` (optional comma-separated fallback models, used when primary model is rate-limited or unavailable)
  - defaults to `meta-llama/llama-3.2-3b-instruct:free,google/gemma-3-27b-it:free`
- `OPENROUTER_MAX_RETRIES` (optional, defaults to `3`)
- `OPENROUTER_MAX_TOKENS` (optional, defaults to `1400`)
- `OPENROUTER_SITE_URL` (optional, sent as HTTP-Referer)
- `OPENROUTER_APP_NAME` (optional, sent as X-Title)
- `FASTER_WHISPER_MODEL_SIZE` (optional, defaults to `large-v3`)
- `FASTER_WHISPER_DEVICE` (optional, defaults to `auto`)
- `FASTER_WHISPER_COMPUTE_TYPE` (optional, defaults to `int8`)

## Endpoints

- GET / -> basic welcome message
- GET /health -> health check status
- POST /process-consultation -> transcribe consultation audio and generate:
  - SOAP clinical document
  - prescription list
  - FHIR R4 document bundle

### `/process-consultation` request

`multipart/form-data` fields:

- `audio_file` (required): consultation audio file
- `patient_id` (optional)
- `encounter_id` (optional)

All generated JSON is returned with `status: "PENDING_REVIEW"` for physician oversight.
