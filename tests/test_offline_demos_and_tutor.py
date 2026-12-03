"""Unit tests for the offline sample walkthroughs, both learner paths, and missing-key guard."""

from __future__ import annotations

from src.ai_provider import GeminiMathsProvider, TutorAIError
from src.config import AppConfig
from src.demo_data import (
    OFFLINE_SCENARIOS,
    get_offline_transcription,
    get_offline_wobble_analysis,
)
from src.tutor_engine import TutorSession


def test_offline_sample_identifies_step_2_and_hides_solution() -> None:
    for lang in ("en", "hi"):
        transcription = get_offline_transcription(lang)  # type: ignore[arg-type]
        analysis = get_offline_wobble_analysis(lang)  # type: ignore[arg-type]

        assert transcription.question_text == "Solve 2(x + 3) = 14"
        assert len(transcription.steps) == 4
        assert analysis.status == "wobble_found"
        assert analysis.first_wobble_step == 2

        combined_opening = " ".join(
            [
                analysis.student_thinking_summary,
                analysis.first_hint,
                analysis.guiding_question,
            ]
        )
        assert "2x + 6 = 14" not in combined_opening
        assert "x = 4" not in combined_opening
        assert "x=4" not in combined_opening


def test_demo_student_1_gets_it_quickly() -> None:
    scenario = OFFLINE_SCENARIOS["gets_it_quickly"]
    session = TutorSession()
    session.start_offline_demo(
        scenario_id=scenario.scenario_id,
        language="en",
        starts_confused=scenario.starts_confused,
    )

    assert session.is_offline_demo is True
    assert session.confused_count == 0
    assert session.analysis is not None
    assert session.analysis.first_wobble_step == 2

    evaluation = session.submit_offline_repair("2x + 6 = 14")
    assert evaluation.is_repaired is True
    assert session.stage == "check"
    assert "x = 4" not in evaluation.next_step_prompt


def test_demo_student_2_needs_another_explanation() -> None:
    scenario = OFFLINE_SCENARIOS["needs_another_explanation"]
    session = TutorSession()
    session.start_offline_demo(
        scenario_id=scenario.scenario_id,
        language="en",
        starts_confused=scenario.starts_confused,
    )

    assert session.confused_count >= 1
    assert session.analysis is not None
    assert "bag" in session.analysis.simpler_representation.lower()
    assert "?" in session.analysis.smaller_question

    first_try = session.submit_offline_repair("2x + 3 = 14")
    assert first_try.is_repaired is False
    assert session.stage == "repair"

    second_try = session.submit_offline_repair("2x + 6 = 14")
    assert second_try.is_repaired is True
    assert session.stage == "check"


def test_live_provider_raises_clear_error_without_api_key() -> None:
    empty_cfg = AppConfig(gemini_api_key=None, gemini_model="gemini-2.5-flash")
    try:
        GeminiMathsProvider(empty_cfg)
        raised = False
    except TutorAIError as exc:
        raised = True
        assert "GEMINI_API_KEY" in str(exc)
    assert raised is True