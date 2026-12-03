"""Google Gen AI SDK wrapper with structured outputs and safe error handling."""

from __future__ import annotations

from google import genai
from google.genai import types
from pydantic import ValidationError

from src.config import AppConfig
from src.schemas import (
    LanguageCode,
    RepairEvaluation,
    TranscribedStep,
    TranscriptionResult,
    WobbleAnalysis,
)


class TutorAIError(Exception):
    """User-safe error raised when live AI analysis fails."""


def _language_instruction(lang: LanguageCode) -> str:
    if lang == "hi":
        return (
            "Write all natural-language explanations, hints, and questions in clear, "
            "encouraging Hindi (Devanagari script) suitable for a Class 10 student in India. "
            "Keep all mathematical equations, variables, numbers, and notation unchanged in standard form."
        )
    return (
        "Write all natural-language explanations, hints, and questions in warm, clear English "
        "suitable for a Class 10 student. Keep all mathematical equations and notation exact."
    )


class GeminiMathsProvider:
    """Encapsulates multimodal transcription and pedagogical step-level diagnosis."""

    def __init__(self, config: AppConfig) -> None:
        if not config.has_api_key:
            raise TutorAIError(
                "No GEMINI_API_KEY is configured. Add it to .env or Streamlit secrets to use live mode."
            )
        self._model = config.gemini_model
        self._client = genai.Client(api_key=config.gemini_api_key)

    def transcribe_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        lang: LanguageCode = "en",
    ) -> TranscriptionResult:
        """Read the maths question and handwritten steps without solving or guessing."""
        prompt = (
            "You are reading a Class 10 student's handwritten maths notebook photo.\n"
            "Task:\n"
            "1. Extract the printed or handwritten maths question statement.\n"
            "2. Extract the student's attempted solution steps in strict top-to-bottom order.\n"
            "3. Do NOT solve the problem or correct the student's mistakes during transcription.\n"
            "4. If any digit, sign (+ or -), variable, or line is smudged or ambiguous, set "
            "uncertain=true for that step and explain what is unclear in uncertainty_note instead of guessing.\n"
            f"{_language_instruction(lang)}"
        )

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                    prompt,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=TranscriptionResult,
                    temperature=0.1,
                ),
            )
            if not response.text:
                raise TutorAIError("The AI model returned an empty response while reading the image.")
            return TranscriptionResult.model_validate_json(response.text)
        except TutorAIError:
            raise
        except ValidationError as exc:
            raise TutorAIError(
                "The AI response did not match the expected transcription format. Please try again."
            ) from exc
        except Exception as exc:
            raise TutorAIError(
                "Could not reach the AI service to read the image. Check your network and API key, then retry."
            ) from exc

    def find_first_wobble(
        self,
        question_text: str,
        steps: list[TranscribedStep],
        lang: LanguageCode = "en",
    ) -> WobbleAnalysis:
        """Identify the earliest invalid transition and craft a Socratic repair prompt."""
        formatted_steps = "\n".join(f"{s.step_number}. {s.expression}" for s in steps)
        prompt = (
            "You are 'Maths Mirror', a supportive Class 10 maths tutor.\n"
            "Analyze the confirmed question and student steps below:\n"
            f"Question: {question_text}\n"
            f"Student Steps:\n{formatted_steps}\n\n"
            "Strict Pedagogical Rules:\n"
            "1. Check transitions line by line from Step 1 onward.\n"
            "2. Identify ONLY the very first step where mathematical reasoning breaks ('first_wobble_step').\n"
            "3. NEVER reveal the corrected line or the final answer in first_hint, guiding_question, "
            "simpler_representation, or smaller_question.\n"
            "4. If all steps shown so far are valid, set status='no_error_found', first_wobble_step=null, "
            "and ask a helpful question about their next step or check.\n"
            "5. If the steps are incomplete or too ambiguous to judge, set status='ambiguous_work' and ask "
            "a clarifying question. Never invent an error.\n"
            "6. Also prepare 'simpler_representation' (a concrete everyday/visual breakdown) and "
            "'smaller_question' in case the student clicks 'I'm still confused'.\n"
            f"{_language_instruction(lang)}"
        )

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=WobbleAnalysis,
                    temperature=0.2,
                ),
            )
            if not response.text:
                raise TutorAIError("The AI model returned an empty diagnosis.")
            return WobbleAnalysis.model_validate_json(response.text)
        except TutorAIError:
            raise
        except ValidationError as exc:
            raise TutorAIError(
                "Received malformed diagnostic output from the AI model. Please retry."
            ) from exc
        except Exception as exc:
            raise TutorAIError(
                "Unable to complete step analysis right now. Please check your connection and try again."
            ) from exc

    def evaluate_repair(
        self,
        question_text: str,
        steps: list[TranscribedStep],
        wobble_step: int,
        student_attempt: str,
        lang: LanguageCode = "en",
    ) -> RepairEvaluation:
        """Check the student's proposed correction for the wobble step."""
        formatted_steps = "\n".join(f"{s.step_number}. {s.expression}" for s in steps)
        prompt = (
            "You are 'Maths Mirror', a kind Class 10 maths tutor.\n"
            f"Question: {question_text}\n"
            f"Original Student Steps:\n{formatted_steps}\n"
            f"The student is repairing Step {wobble_step}.\n"
            f"Student's new repair attempt for Step {wobble_step}: {student_attempt}\n\n"
            "Rules:\n"
            f"1. Decide if the student's new line mathematically fixes Step {wobble_step}.\n"
            "2. If correct (is_repaired=true): praise their reasoning briefly and ask them to write "
            "the NEXT step of the solution themselves. Do NOT solve the rest of the problem for them.\n"
            "3. If still incorrect (is_repaired=false): acknowledge what they tried kindly, point out "
            "what still needs adjustment without giving away the answer, and invite another try.\n"
            f"{_language_instruction(lang)}"
        )

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=RepairEvaluation,
                    temperature=0.2,
                ),
            )
            if not response.text:
                raise TutorAIError("The AI model returned an empty evaluation.")
            return RepairEvaluation.model_validate_json(response.text)
        except TutorAIError:
            raise
        except ValidationError as exc:
            raise TutorAIError(
                "Could not validate the tutor's evaluation response. Please try again."
            ) from exc
        except Exception as exc:
            raise TutorAIError(
                "Unable to check your repair right now. Please try again."
            ) from exc