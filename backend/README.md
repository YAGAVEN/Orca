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
- POST /audio-to-transcript -> transcribe uploaded audio only
- POST /text-to-structured -> extract prescription details from input text only
- POST /process-consultation -> sequential pipeline:
  1.  transcribe audio
  2.  extract prescription details from transcript

### `/audio-to-transcript` request

`multipart/form-data` fields:

- `audio_file` (required): audio file to transcribe

### `/audio-to-transcript` response

JSON fields:

- `transcript`
- `transcription_confidence`
- `review_required`
- `review_reasons`

### `/text-to-structured` request

`application/json` body:

- `text` (required)
- `patient_id` (optional)
- `encounter_id` (optional)

### `/text-to-structured` response

Prescription-only JSON:

- `status`
- `items[]` with:
  - `drug_name`
  - `dosage`
  - `frequency`
  - `duration`
  - `instructions`
  - `rxnorm_code`

### `/process-consultation` request

`multipart/form-data` fields:

- `audio_file` (required): consultation audio file
- `patient_id` (optional)
- `encounter_id` (optional)

### `/process-consultation` response

Combined JSON returned by running both steps one by one:

- `transcript`
- `transcription_confidence`
- `review_required`
- `review_reasons`
- `prescription` (same shape as `/text-to-structured` response)
