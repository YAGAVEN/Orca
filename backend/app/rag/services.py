from __future__ import annotations

import asyncio
import json
import math
import mimetypes
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from typing import Any

import httpx
from faster_whisper import WhisperModel

from app.rag.prompts import LLAMA_SYSTEM_PROMPT, MEDICAL_TRANSCRIPTION_INITIAL_PROMPT
from app.rag.schemas import ConsultationResponse

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_OPENROUTER_MODEL = "meta-llama/llama-3.3-70b-instruct:free"
DEFAULT_FASTER_WHISPER_MODEL_SIZE = "large-v3"
DEFAULT_FASTER_WHISPER_DEVICE = "auto"
DEFAULT_FASTER_WHISPER_COMPUTE_TYPE = "int8"
WHISPER_CONFIDENCE_THRESHOLD = 0.7

_whisper_model_lock = Lock()
_whisper_model: WhisperModel | None = None


class OpenRouterRateLimitError(Exception):
    pass


class UpstreamServiceError(Exception):
    pass


@dataclass
class TranscriptionResult:
    text: str
    confidence: float
    review_reasons: list[str]


def _clamp(value: float, min_value: float = 0.0, max_value: float = 1.0) -> float:
    return max(min_value, min(max_value, value))


def _normalize_faster_whisper_confidence(segments: list[Any]) -> float:
    if not segments:
        return 0.0

    weighted_score = 0.0
    total_weight = 0.0
    for segment in segments:
        text = str(getattr(segment, "text", ""))
        weight = max(1, len(text.strip()))
        avg_logprob = float(getattr(segment, "avg_logprob", -2.0))
        no_speech_prob = float(getattr(segment, "no_speech_prob", 0.0))
        logprob_score = _clamp(math.exp(avg_logprob))
        speech_score = _clamp(1.0 - no_speech_prob)
        segment_score = _clamp((logprob_score * 0.7) + (speech_score * 0.3))
        weighted_score += segment_score * weight
        total_weight += weight

    return _clamp(weighted_score / total_weight) if total_weight else 0.0


def _extract_json_object(raw_content: str) -> dict[str, Any]:
    cleaned = raw_content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start >= 0 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


def _get_whisper_model() -> WhisperModel:
    global _whisper_model
    if _whisper_model is not None:
        return _whisper_model

    with _whisper_model_lock:
        if _whisper_model is None:
            model_size = os.getenv(
                "FASTER_WHISPER_MODEL_SIZE", DEFAULT_FASTER_WHISPER_MODEL_SIZE
            )
            device = os.getenv("FASTER_WHISPER_DEVICE", DEFAULT_FASTER_WHISPER_DEVICE)
            compute_type = os.getenv(
                "FASTER_WHISPER_COMPUTE_TYPE", DEFAULT_FASTER_WHISPER_COMPUTE_TYPE
            )
            _whisper_model = WhisperModel(
                model_size, device=device, compute_type=compute_type
            )
    return _whisper_model


class DocumentationAgent:
    def __init__(self) -> None:
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        if not openrouter_api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not configured.")

        self._whisper_model = _get_whisper_model()
        self._openrouter_api_key = openrouter_api_key
        self._openrouter_model = os.getenv("OPENROUTER_MODEL", DEFAULT_OPENROUTER_MODEL)

    def _transcribe_audio_sync(
        self, audio_bytes: bytes, filename: str, content_type: str | None
    ) -> TranscriptionResult:
        suffix = Path(filename).suffix or mimetypes.guess_extension(content_type or "") or ".wav"
        temp_path = ""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_audio:
                temp_audio.write(audio_bytes)
                temp_path = temp_audio.name

            segments_iter, _ = self._whisper_model.transcribe(
                temp_path,
                initial_prompt=MEDICAL_TRANSCRIPTION_INITIAL_PROMPT,
                beam_size=5,
                temperature=0.0,
                vad_filter=True,
                condition_on_previous_text=True,
            )
            segments = list(segments_iter)
        except Exception as exc:
            raise UpstreamServiceError("faster-whisper transcription failed.") from exc
        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

        text = " ".join(str(getattr(segment, "text", "")).strip() for segment in segments).strip()
        confidence = _normalize_faster_whisper_confidence(segments)
        review_reasons: list[str] = []
        if confidence < WHISPER_CONFIDENCE_THRESHOLD:
            review_reasons.append(
                "Review Required: transcription confidence below 0.70 threshold."
            )
        return TranscriptionResult(
            text=text, confidence=confidence, review_reasons=review_reasons
        )

    async def transcribe_audio(
        self, audio_bytes: bytes, filename: str, content_type: str | None
    ) -> TranscriptionResult:
        return await asyncio.to_thread(
            self._transcribe_audio_sync,
            audio_bytes,
            filename,
            content_type,
        )

    async def generate_documents(
        self, transcript: str, patient_id: str | None, encounter_id: str | None
    ) -> dict[str, Any]:
        user_prompt = (
            "Generate the required medical documentation from this transcript.\n"
            f"patient_id: {patient_id or 'Not provided'}\n"
            f"encounter_id: {encounter_id or 'Not provided'}\n\n"
            f"Transcript:\n{transcript}"
        )
        payload = {
            "model": self._openrouter_model,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": LLAMA_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self._openrouter_api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    OPENROUTER_API_URL, headers=headers, json=payload
                )
                if response.status_code == 429:
                    raise OpenRouterRateLimitError(
                        "OpenRouter rate limit reached. Retry later."
                    )
                try:
                    response.raise_for_status()
                except httpx.HTTPStatusError as exc:
                    raise UpstreamServiceError(
                        f"OpenRouter request failed with status {response.status_code}."
                    ) from exc
        except httpx.RequestError as exc:
            raise UpstreamServiceError("OpenRouter request failed due to network error.") from exc

        try:
            response_data = response.json()
        except json.JSONDecodeError as exc:
            raise UpstreamServiceError("OpenRouter returned non-JSON response.") from exc
        content = (
            response_data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )
        if not content:
            raise UpstreamServiceError("OpenRouter returned an empty completion.")

        try:
            return _extract_json_object(content)
        except json.JSONDecodeError as exc:
            raise UpstreamServiceError("OpenRouter output was not valid JSON.") from exc

    async def process(
        self,
        audio_bytes: bytes,
        filename: str,
        content_type: str | None,
        patient_id: str | None = None,
        encounter_id: str | None = None,
    ) -> ConsultationResponse:
        transcription = await self.transcribe_audio(audio_bytes, filename, content_type)
        generated = await self.generate_documents(
            transcript=transcription.text,
            patient_id=patient_id,
            encounter_id=encounter_id,
        )

        clinical_document = generated.get("clinical_document", {})
        prescription = generated.get("prescription", {})
        fhir_document = generated.get("fhir_document", {})

        payload = {
            "status": "PENDING_REVIEW",
            "review_required": bool(transcription.review_reasons),
            "review_reasons": transcription.review_reasons,
            "transcription_confidence": round(transcription.confidence, 4),
            "transcript": transcription.text,
            "clinical_document": {
                "status": "PENDING_REVIEW",
                "soap_note": clinical_document.get("soap_note", ""),
                "sections": clinical_document.get("sections", {}),
            },
            "prescription": {
                "status": "PENDING_REVIEW",
                "items": prescription.get("items", []),
            },
            "fhir_document": {
                "status": "PENDING_REVIEW",
                "bundle": fhir_document.get("bundle", {}),
            },
        }
        return ConsultationResponse.model_validate(payload)
