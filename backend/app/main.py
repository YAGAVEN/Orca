from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import ValidationError
from dotenv import load_dotenv

from app.rag import (
    ConsultationResponse,
    DocumentationAgent,
    OpenRouterRateLimitError,
    UpstreamServiceError,
)

load_dotenv()

app = FastAPI(title="Orca API", version="0.1.0")


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Orca backend is running"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/process-consultation", response_model=ConsultationResponse)
async def process_consultation(
    audio_file: UploadFile = File(...),
    patient_id: str | None = Form(default=None),
    encounter_id: str | None = Form(default=None),
) -> ConsultationResponse:
    audio_bytes = await audio_file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Audio file is empty.")

    try:
        agent = DocumentationAgent()
        return await agent.process(
            audio_bytes=audio_bytes,
            filename=audio_file.filename or "consultation_audio",
            content_type=audio_file.content_type,
            patient_id=patient_id,
            encounter_id=encounter_id,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except OpenRouterRateLimitError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    except UpstreamServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Generated documentation failed schema validation: {exc.errors()}",
        ) from exc
