from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class SOAPSections(BaseModel):
    subjective: str = ""
    objective: str = ""
    assessment: str = ""
    plan: str = ""


class ClinicalDocument(BaseModel):
    status: Literal["PENDING_REVIEW"] = "PENDING_REVIEW"
    soap_note: str = ""
    sections: SOAPSections = Field(default_factory=SOAPSections)


class PrescriptionItem(BaseModel):
    drug_name: str
    dosage: str
    frequency: str
    duration: str
    instructions: str | None = None
    rxnorm_code: str | None = None


class PrescriptionDocument(BaseModel):
    status: Literal["PENDING_REVIEW"] = "PENDING_REVIEW"
    items: list[PrescriptionItem] = Field(default_factory=list)


class FHIRDocument(BaseModel):
    status: Literal["PENDING_REVIEW"] = "PENDING_REVIEW"
    bundle: dict[str, Any]

    @model_validator(mode="after")
    def validate_bundle_shape(self) -> "FHIRDocument":
        bundle = self.bundle
        if bundle.get("resourceType") != "Bundle":
            raise ValueError("FHIR output must be a Bundle resource.")
        if bundle.get("type") != "document":
            raise ValueError("FHIR Bundle must have type=document.")

        entries = bundle.get("entry")
        if not isinstance(entries, list) or not entries:
            raise ValueError("FHIR Bundle must contain at least one entry.")

        first_resource = (entries[0] or {}).get("resource", {})
        if first_resource.get("resourceType") != "Composition":
            raise ValueError("FHIR Bundle first entry must be Composition.")

        for entry in entries:
            resource = (entry or {}).get("resource", {})
            resource_type = resource.get("resourceType")
            codings = (
                resource.get("code", {}).get("coding", [])
                if resource_type == "Condition"
                else resource.get("medicationCodeableConcept", {}).get("coding", [])
                if resource_type == "MedicationRequest"
                else []
            )
            if resource_type == "Condition" and codings:
                has_icd10 = any(
                    "icd-10" in str(c.get("system", "")).lower() for c in codings
                )
                if not has_icd10:
                    raise ValueError("Condition coding must include ICD-10-CM system.")
            if resource_type == "MedicationRequest" and codings:
                has_rxnorm = any(
                    "rxnorm" in str(c.get("system", "")).lower() for c in codings
                )
                if not has_rxnorm:
                    raise ValueError(
                        "MedicationRequest coding must include RxNorm system."
                    )
        return self


class ConsultationResponse(BaseModel):
    status: Literal["PENDING_REVIEW"] = "PENDING_REVIEW"
    review_required: bool = False
    review_reasons: list[str] = Field(default_factory=list)
    transcription_confidence: float = Field(ge=0.0, le=1.0)
    transcript: str
    clinical_document: ClinicalDocument
    prescription: PrescriptionDocument
    fhir_document: FHIRDocument


class AudioTranscriptionResponse(BaseModel):
    transcript: str
    transcription_confidence: float = Field(ge=0.0, le=1.0)
    review_required: bool = False
    review_reasons: list[str] = Field(default_factory=list)


class ProcessConsultationResponse(BaseModel):
    transcript: str
    transcription_confidence: float = Field(ge=0.0, le=1.0)
    review_required: bool = False
    review_reasons: list[str] = Field(default_factory=list)
    prescription: PrescriptionDocument


class TextToStructuredRequest(BaseModel):
    text: str = Field(min_length=1)
    patient_id: str | None = None
    encounter_id: str | None = None


class StructuredPrescriptionToPdfRequest(BaseModel):
    prescription: PrescriptionDocument
    patient_id: str | None = None
    encounter_id: str | None = None
    file_name: str | None = None
