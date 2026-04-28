from fastapi import FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from dotenv import load_dotenv

from app.documentation_agent import (
    AudioTranscriptionResponse,
    DocumentationAgent,
    OpenRouterRateLimitError,
    ProcessConsultationResponse,
    PrescriptionDocument,
    StructuredPrescriptionToPdfRequest,
    TextToStructuredRequest,
    UpstreamServiceError,
)
from app.documentation_agent.pdf_service import build_prescription_pdf

load_dotenv()

app = FastAPI(title="Orca API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Orca backend is running"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/audio-to-transcript", response_model=AudioTranscriptionResponse)
async def audio_to_transcript(audio_file: UploadFile = File(...)) -> AudioTranscriptionResponse:
    audio_bytes = await audio_file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Audio file is empty.")

    try:
        agent = DocumentationAgent()
        transcription = await agent.transcribe_audio(
            audio_bytes=audio_bytes,
            filename=audio_file.filename or "transcription_audio",
            content_type=audio_file.content_type,
        )
        return AudioTranscriptionResponse(
            transcript=transcription.text,
            transcription_confidence=round(transcription.confidence, 4),
            review_required=bool(transcription.review_reasons),
            review_reasons=transcription.review_reasons,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except UpstreamServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/text-to-structured", response_model=PrescriptionDocument)
async def text_to_structured(payload: TextToStructuredRequest) -> PrescriptionDocument:
    try:
        agent = DocumentationAgent()
        return await agent.structure_text(
            text=payload.text,
            patient_id=payload.patient_id,
            encounter_id=payload.encounter_id,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Generated documentation failed schema validation: {exc.errors()}",
        ) from exc


@app.post("/text-to-structured/pdf")
async def text_to_structured_pdf(payload: StructuredPrescriptionToPdfRequest) -> Response:
    try:
        pdf_bytes = build_prescription_pdf(
            prescription=payload.prescription,
            patient_id=payload.patient_id,
            encounter_id=payload.encounter_id,
        )
        filename_suffix = payload.file_name or payload.encounter_id or "prescription"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="prescription_{filename_suffix}.pdf"'
                )
            },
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


@app.post("/process-consultation", response_model=ProcessConsultationResponse)
async def process_consultation(
    audio_file: UploadFile = File(...),
    patient_id: str | None = Form(default=None),
    encounter_id: str | None = Form(default=None),
) -> ProcessConsultationResponse:
    audio_bytes = await audio_file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Audio file is empty.")

    try:
        agent = DocumentationAgent()
        transcription = await agent.transcribe_audio(
            audio_bytes=audio_bytes,
            filename=audio_file.filename or "consultation_audio",
            content_type=audio_file.content_type,
        )
        prescription = await agent.structure_text(
            text=transcription.text,
            patient_id=patient_id,
            encounter_id=encounter_id,
        )
        return ProcessConsultationResponse(
            transcript=transcription.text,
            transcription_confidence=round(transcription.confidence, 4),
            review_required=bool(transcription.review_reasons),
            review_reasons=transcription.review_reasons,
            prescription=prescription,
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
