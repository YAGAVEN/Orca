from __future__ import annotations

import asyncio
import json
import math
import mimetypes
import os
import random
import tempfile
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from typing import Any

import httpx
from faster_whisper import WhisperModel

from app.documentation_agent.prompts import (
    LLAMA_PRESCRIPTION_ONLY_PROMPT,
    LLAMA_SYSTEM_PROMPT,
    MEDICAL_TRANSCRIPTION_INITIAL_PROMPT,
)
from app.documentation_agent.schemas import ConsultationResponse, PrescriptionDocument

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_OPENROUTER_MODEL = "meta-llama/llama-3.3-70b-instruct:free"
DEFAULT_OPENROUTER_FALLBACK_MODELS = [
    "meta-llama/llama-3.2-3b-instruct:free",
    "google/gemma-3-27b-it:free",
]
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


def _extract_openrouter_error_message(response: httpx.Response) -> str | None:
    try:
        payload = response.json()
    except json.JSONDecodeError:
        return None

    error = payload.get("error")
    if isinstance(error, dict):
        message = error.get("message")
        if isinstance(message, str) and message.strip():
            return message.strip()
    if isinstance(error, str) and error.strip():
        return error.strip()
    detail = payload.get("detail")
    if isinstance(detail, str) and detail.strip():
        return detail.strip()
    message = payload.get("message")
    if isinstance(message, str) and message.strip():
        return message.strip()
    return None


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
        openrouter_model = os.getenv(
            "OPENROUTER_MODEL", DEFAULT_OPENROUTER_MODEL
        )
        fallback_models_raw = os.getenv("OPENROUTER_FALLBACK_MODELS", "")
        openrouter_max_retries = int(os.getenv("OPENROUTER_MAX_RETRIES", "3"))
        openrouter_max_tokens = int(os.getenv("OPENROUTER_MAX_TOKENS", "1400"))
        site_url = os.getenv("OPENROUTER_SITE_URL", "").strip()
        app_name = os.getenv("OPENROUTER_APP_NAME", "").strip()

        self._whisper_model = _get_whisper_model()
        self._openrouter_api_key = openrouter_api_key
        self._openrouter_model = openrouter_model
        self._openrouter_fallback_models = [
            model.strip()
            for model in fallback_models_raw.split(",")
            if model.strip()
        ] or DEFAULT_OPENROUTER_FALLBACK_MODELS
        self._openrouter_max_retries = max(0, openrouter_max_retries)
        self._openrouter_max_tokens = max(256, openrouter_max_tokens)
        self._openrouter_site_url = site_url
        self._openrouter_app_name = app_name

    def _candidate_models(self) -> list[str]:
        # Keep declared order while removing duplicates.
        models = [self._openrouter_model, *self._openrouter_fallback_models]
        unique_models: list[str] = []
        for model in models:
            if model not in unique_models:
                unique_models.append(model)
        return unique_models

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

    async def _repair_json_output(
        self,
        client: httpx.AsyncClient,
        headers: dict[str, str],
        malformed_content: str,
        model_candidates: list[str],
        preferred_model: str | None = None,
    ) -> dict[str, Any]:
        ordered_models = [preferred_model, *model_candidates] if preferred_model else model_candidates
        deduped_models: list[str] = []
        for model in ordered_models:
            if model and model not in deduped_models:
                deduped_models.append(model)

        repair_messages = [
            {
                "role": "system",
                "content": (
                    "You are a strict JSON repair tool. Convert the provided text into a valid JSON "
                    "object only. Return JSON only, with no markdown fences or commentary."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Repair this into valid JSON while preserving original meaning and keys as much as "
                    "possible:\n\n"
                    f"{malformed_content}"
                ),
            },
        ]

        for model in deduped_models:
            repair_payload = {
                "model": model,
                "temperature": 0.0,
                "max_tokens": self._openrouter_max_tokens,
                "messages": repair_messages,
            }
            repair_response = await client.post(
                OPENROUTER_API_URL,
                headers=headers,
                json=repair_payload,
            )
            if repair_response.status_code in (429, 404):
                continue
            if repair_response.is_error:
                continue

            try:
                repair_response_data = repair_response.json()
            except json.JSONDecodeError:
                continue

            repaired_content = (
                repair_response_data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )
            if not repaired_content:
                continue
            try:
                return _extract_json_object(repaired_content)
            except json.JSONDecodeError:
                continue

        raise UpstreamServiceError(
            "OpenRouter output was not valid JSON, and automatic JSON repair failed."
        )

    async def generate_documents(
        self,
        transcript: str,
        patient_id: str | None,
        encounter_id: str | None,
        mode: str = "full",
    ) -> dict[str, Any]:
        if mode == "prescription_only":
            system_prompt = LLAMA_PRESCRIPTION_ONLY_PROMPT
            user_prompt = (
                "Extract only prescription details from this consultation text.\n"
                f"patient_id: {patient_id or 'Not provided'}\n"
                f"encounter_id: {encounter_id or 'Not provided'}\n\n"
                f"Consultation Text:\n{transcript}"
            )
        else:
            system_prompt = LLAMA_SYSTEM_PROMPT
            user_prompt = (
                "Generate the required medical documentation from this transcript.\n"
                f"patient_id: {patient_id or 'Not provided'}\n"
                f"encounter_id: {encounter_id or 'Not provided'}\n\n"
                f"Transcript:\n{transcript}"
            )
        payload = {
            "temperature": 0.1,
            "max_tokens": self._openrouter_max_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self._openrouter_api_key}",
            "Content-Type": "application/json",
        }
        if self._openrouter_site_url:
            headers["HTTP-Referer"] = self._openrouter_site_url
        if self._openrouter_app_name:
            headers["X-Title"] = self._openrouter_app_name

        model_candidates = self._candidate_models()
        rate_limited_models: list[str] = []
        unavailable_models: list[str] = []
        successful_model: str | None = None
        parsed_output: dict[str, Any] | None = None
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response: httpx.Response | None = None
                for model in model_candidates:
                    for attempt in range(self._openrouter_max_retries + 1):
                        include_response_format = True
                        while True:
                            request_payload = {**payload, "model": model}
                            if not include_response_format:
                                request_payload.pop("response_format", None)
                            response = await client.post(
                                OPENROUTER_API_URL,
                                headers=headers,
                                json=request_payload,
                            )

                            # Some models reject response_format=json_object. Retry once without it.
                            if (
                                include_response_format
                                and response.status_code == 400
                                and "response_format"
                                in (_extract_openrouter_error_message(response) or "").lower()
                            ):
                                include_response_format = False
                                continue
                            break

                        if response.status_code not in (429, 404):
                            successful_model = model
                            break

                        if response.status_code == 429:
                            if model not in rate_limited_models:
                                rate_limited_models.append(model)

                            if attempt >= self._openrouter_max_retries:
                                break

                            retry_after_header = response.headers.get("Retry-After")
                            if retry_after_header and retry_after_header.isdigit():
                                sleep_seconds = max(1.0, float(retry_after_header))
                            else:
                                # Exponential backoff with jitter for shared free-tier pools.
                                sleep_seconds = min((2**attempt) + random.uniform(0.2, 0.8), 12.0)

                            await asyncio.sleep(sleep_seconds)
                            continue

                        if model not in unavailable_models:
                            unavailable_models.append(model)
                        break

                    if response is not None and response.status_code not in (429, 404):
                        break

                if response is not None and response.status_code == 429:
                    tried = ", ".join(rate_limited_models or model_candidates)
                    raise OpenRouterRateLimitError(
                        "OpenRouter rate limit reached for models: "
                        f"{tried}. Set OPENROUTER_MODEL to a paid/less-busy model, "
                        "configure OPENROUTER_FALLBACK_MODELS, reduce request frequency, "
                        "or increase retry window."
                    )

                if response is not None and response.status_code == 404:
                    unavailable = ", ".join(unavailable_models or model_candidates)
                    raise UpstreamServiceError(
                        "OpenRouter could not find any configured models: "
                        f"{unavailable}. Update OPENROUTER_MODEL/OPENROUTER_FALLBACK_MODELS "
                        "to currently available model IDs."
                    )

                if response is None:
                    raise UpstreamServiceError(
                        "OpenRouter request did not return a response."
                    )

                try:
                    response.raise_for_status()
                except httpx.HTTPStatusError as exc:
                    error_message = _extract_openrouter_error_message(response)
                    suffix = f": {error_message}" if error_message else "."
                    raise UpstreamServiceError(
                        f"OpenRouter request failed with status {response.status_code}{suffix}"
                    ) from exc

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
                    parsed_output = _extract_json_object(content)
                except json.JSONDecodeError:
                    parsed_output = await self._repair_json_output(
                        client=client,
                        headers=headers,
                        malformed_content=content,
                        model_candidates=model_candidates,
                        preferred_model=successful_model,
                    )
        except httpx.RequestError as exc:
            raise UpstreamServiceError("OpenRouter request failed due to network error.") from exc

        if parsed_output is None:
            raise UpstreamServiceError("OpenRouter request did not return parsable output.")
        return parsed_output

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

    async def structure_text(
        self,
        text: str,
        patient_id: str | None = None,
        encounter_id: str | None = None,
    ) -> PrescriptionDocument:
        generated = await self.generate_documents(
            transcript=text,
            patient_id=patient_id,
            encounter_id=encounter_id,
            mode="prescription_only",
        )

        items = generated.get("items")
        if items is None and isinstance(generated.get("prescription"), dict):
            items = generated.get("prescription", {}).get("items")

        payload = {
            "status": "PENDING_REVIEW",
            "items": items or [],
        }
        return PrescriptionDocument.model_validate(payload)
