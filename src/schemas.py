"""Validated data models for transcription, error diagnosis, and tutoring turns."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, field_validator


LanguageCode = Literal["en", "hi"]
DiagnosticStatus = Literal["wobble_found", "no_error_found", "ambiguous_work"]


class TranscribedStep(BaseModel):
    """A single ordered line from the student's handwritten attempt."""

    step_number: int = Field(..., ge=1, description="1-based step index.")
    expression: str = Field(..., min_length=1, description="Mathematical expression written.")
    uncertain: bool = Field(
        default=False,
        description="True if handwriting is unclear and needs student confirmation.",
    )
    uncertainty_note: str = Field(
        default="",
        description="Short note explaining which symbol or digit is hard to read.",
    )

    @field_validator("expression")
    @classmethod
    def strip_expression(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Step expression cannot be empty.")
        return cleaned


class TranscriptionResult(BaseModel):
    """Structured result of reading the uploaded maths question and attempt."""

    question_text: str = Field(..., min_length=1)
    question_uncertain: bool = Field(default=False)
    steps: list[TranscribedStep] = Field(..., min_length=1)
    overall_clarity_note: str = Field(default="")

    @property
    def has_uncertain_items(self) -> bool:
        return self.question_uncertain or any(step.uncertain for step in self.steps)


class WobbleAnalysis(BaseModel):
    """Structured diagnosis identifying at most the first invalid transition."""

    status: DiagnosticStatus
    first_wobble_step: int | None = Field(
        default=None,
        ge=1,
        description="1-based step number where the earliest invalid transition occurs.",
    )
    concept_tag: str = Field(
        default="",
        description="Short label for the underlying concept (e.g., distributive property).",
    )
    student_thinking_summary: str = Field(
        ...,
        min_length=1,
        description="Empathetic observation of what the student did up to that step.",
    )
    first_hint: str = Field(
        ...,
        min_length=1,
        description="One short, kind hint pointing to the wobble without giving the answer.",
    )
    guiding_question: str = Field(
        ...,
        min_length=1,
        description="One specific question helping the student repair the step themselves.",
    )
    simpler_representation: str = Field(
        ...,
        min_length=1,
        description="A concrete visual/numeric breakdown used if the student is still confused.",
    )
    smaller_question: str = Field(
        ...,
        min_length=1,
        description="A smaller, bite-sized question paired with the simpler representation.",
    )


class RepairEvaluation(BaseModel):
    """Structured evaluation of a student's attempted repair of the wobble step."""

    is_repaired: bool = Field(
        ...,
        description="True if the student's proposed step fixes the mathematical transition.",
    )
    feedback: str = Field(
        ...,
        min_length=1,
        description="Kind, concise response acknowledging progress or gently nudging.",
    )
    next_step_prompt: str = Field(
        ...,
        min_length=1,
        description="Prompt asking the student to work out the next step or retry.",
    )