"""Framework-independent tutoring state machine and pedagogical helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from src.demo_data import (
    evaluate_offline_repair,
    get_offline_transcription,
    get_offline_wobble_analysis,
)
from src.schemas import (
    LanguageCode,
    RepairEvaluation,
    TranscribedStep,
    TranscriptionResult,
    WobbleAnalysis,
)

JourneyStage = Literal["read", "wobble", "repair", "check"]
SessionMode = Literal["live", "offline_demo"]


@dataclass
class TutorSession:
    """Holds all state for a single Maths Mirror tutoring walkthrough."""

    mode: SessionMode = "offline_demo"
    language: LanguageCode = "en"
    stage: JourneyStage = "read"
    demo_scenario_id: str | None = None
    transcription: TranscriptionResult | None = None
    confirmed_question: str = ""
    confirmed_steps: list[TranscribedStep] = field(default_factory=list)
    analysis: WobbleAnalysis | None = None
    confused_count: int = 0
    repair_history: list[tuple[str, RepairEvaluation]] = field(default_factory=list)

    @property
    def is_offline_demo(self) -> bool:
        return self.mode == "offline_demo"

    def start_offline_demo(
        self,
        scenario_id: str,
        language: LanguageCode = "en",
        starts_confused: bool = False,
    ) -> None:
        """Initialize an offline sample walkthrough without any API call."""
        transcription = get_offline_transcription(language)
        analysis = get_offline_wobble_analysis(language)
        self.mode = "offline_demo"
        self.language = language
        self.demo_scenario_id = scenario_id
        self.transcription = transcription
        self.confirmed_question = transcription.question_text
        self.confirmed_steps = list(transcription.steps)
        self.analysis = analysis
        self.confused_count = 1 if starts_confused else 0
        self.repair_history = []
        self.stage = "repair"

    def load_live_transcription(
        self,
        transcription: TranscriptionResult,
        language: LanguageCode,
    ) -> None:
        """Store AI transcription and move to the student confirmation step."""
        self.mode = "live"
        self.language = language
        self.demo_scenario_id = None
        self.transcription = transcription
        self.confirmed_question = transcription.question_text
        self.confirmed_steps = list(transcription.steps)
        self.analysis = None
        self.confused_count = 0
        self.repair_history = []
        self.stage = "read"

    def confirm_steps_and_set_analysis(
        self,
        question_text: str,
        steps: list[TranscribedStep],
        analysis: WobbleAnalysis,
    ) -> None:
        """Save confirmed steps and diagnostic analysis, advancing the journey stage."""
        self.confirmed_question = question_text.strip()
        self.confirmed_steps = list(steps)
        self.analysis = analysis
        self.confused_count = 0
        self.repair_history = []
        self.stage = "repair" if analysis.status == "wobble_found" else "wobble"

    def mark_still_confused(self) -> None:
        """Escalate scaffolding when the student asks for another explanation."""
        self.confused_count += 1
        if self.stage == "wobble":
            self.stage = "repair"

    def record_repair_evaluation(
        self,
        student_attempt: str,
        evaluation: RepairEvaluation,
    ) -> None:
        """Record the outcome of a student's repair attempt."""
        self.repair_history.append((student_attempt.strip(), evaluation))
        self.stage = "check" if evaluation.is_repaired else "repair"

    def submit_offline_repair(self, student_attempt: str) -> RepairEvaluation:
        """Evaluate a repair attempt using deterministic offline demo logic."""
        evaluation = evaluate_offline_repair(student_attempt, lang=self.language)
        self.record_repair_evaluation(student_attempt, evaluation)
        return evaluation


def get_progress_steps(lang: LanguageCode = "en") -> list[tuple[JourneyStage, str]]:
    """Return ordered progress stages for the Maths Mirror journey bar."""
    if lang == "hi":
        return [
            ("read", "1. पढ़ें (Read)"),
            ("wobble", "2. पहला डगमग बिंदु खोजें"),
            ("repair", "3. सुधार का प्रयास करें"),
            ("check", "4. अपनी सोच जांचें"),
        ]
    return [
        ("read", "1. Read"),
        ("wobble", "2. Find the first wobble"),
        ("repair", "3. Try a repair"),
        ("check", "4. Check your reasoning"),
    ]