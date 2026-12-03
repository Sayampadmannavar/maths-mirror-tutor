"""Streamlit entrypoint for Maths Mirror — Class 10 Socratic Maths Tutor."""

from __future__ import annotations

import streamlit as st

from src.ai_provider import GeminiMathsProvider, TutorAIError
from src.config import load_config
from src.demo_data import OFFLINE_SCENARIOS
from src.schemas import LanguageCode
from src.tutor_engine import TutorSession, get_progress_steps
from src.ui_copy import t
from src.validation import parse_edited_steps, validate_uploaded_image

st.set_page_config(
    page_title="Maths Mirror — Class 10 Maths Tutor",
    page_icon="🪞",
    layout="centered",
)

CUSTOM_CSS = """
<style>
.mirror-card {
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 12px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.9rem;
    background-color: rgba(250, 250, 252, 0.04);
}
.step-row {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    padding: 0.45rem 0.7rem;
    border-radius: 8px;
    margin-bottom: 0.35rem;
    border-left: 4px solid rgba(128, 128, 128, 0.35);
}
.step-wobble {
    background-color: rgba(245, 158, 11, 0.16);
    border-left: 4px solid #f59e0b;
    font-weight: 600;
}
.step-ok {
    background-color: rgba(16, 185, 129, 0.10);
    border-left: 4px solid #10b981;
}
.progress-pill {
    display: inline-block;
    padding: 0.35rem 0.65rem;
    border-radius: 999px;
    font-size: 0.85rem;
    margin-right: 0.35rem;
    margin-bottom: 0.35rem;
    border: 1px solid rgba(128, 128, 128, 0.3);
}
.progress-active {
    background-color: #2563eb;
    color: #ffffff;
    border-color: #2563eb;
    font-weight: 600;
}
</style>
"""


def _get_session() -> TutorSession:
    if "tutor_session" not in st.session_state:
        st.session_state.tutor_session = TutorSession()
    return st.session_state.tutor_session


def _render_progress_bar(session: TutorSession, lang: LanguageCode) -> None:
    stages = get_progress_steps(lang)
    pills_html = []
    for stage_key, label in stages:
        active_cls = "progress-active" if session.stage == stage_key else ""
        pills_html.append(f'<span class="progress-pill {active_cls}">{label}</span>')
    st.markdown("".join(pills_html), unsafe_allow_html=True)


def _render_steps_with_highlight(session: TutorSession, lang: LanguageCode) -> None:
    wobble_num = session.analysis.first_wobble_step if session.analysis else None
    for step in session.confirmed_steps:
        is_wobble = wobble_num is not None and step.step_number == wobble_num
        css_cls = "step-row step-wobble" if is_wobble else "step-row step-ok"
        tag = "  ← first wobble" if (is_wobble and lang == "en") else ""
        if is_wobble and lang == "hi":
            tag = "  ← पहला डगमग बिंदु"
        st.markdown(
            f'<div class="{css_cls}">{step.step_number}. {step.expression}{tag}</div>',
            unsafe_allow_html=True,
        )


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    config = load_config()
    session = _get_session()

    header_col, lang_col = st.columns([3, 1.3])
    with header_col:
        st.title(t(session.language, "app_title"))
        st.caption(t(session.language, "app_tagline"))
    with lang_col:
        selected_lang = st.selectbox(
            t(session.language, "language_label"),
            options=["en", "hi"],
            format_func=lambda code: "English" if code == "en" else "हिन्दी (Hindi)",
            index=0 if session.language == "en" else 1,
        )
        if selected_lang != session.language:
            session.language = selected_lang
            if session.is_offline_demo and session.demo_scenario_id:
                scenario = OFFLINE_SCENARIOS[session.demo_scenario_id]
                session.start_offline_demo(
                    scenario_id=scenario.scenario_id,
                    language=selected_lang,
                    starts_confused=scenario.starts_confused,
                )
                st.session_state["repair_input"] = (
                    scenario.suggested_repair_en
                    if selected_lang == "en"
                    else scenario.suggested_repair_hi
                )
            st.rerun()

    lang: LanguageCode = session.language
    st.info(t(lang, "privacy_notice"))

    # Offline Demonstration Launcher
    st.subheader(t(lang, "demo_section_title"))
    st.write(t(lang, "demo_section_help"))

    demo_cols = st.columns(2)
    for idx, scenario_key in enumerate(["gets_it_quickly", "needs_another_explanation"]):
        scenario = OFFLINE_SCENARIOS[scenario_key]
        with demo_cols[idx]:
            btn_label = scenario.label_en if lang == "en" else scenario.label_hi
            desc = scenario.description_en if lang == "en" else scenario.description_hi
            st.markdown(f"**{btn_label}**")
            st.caption(desc)
            if st.button(btn_label, key=f"btn_{scenario_key}", use_container_width=True):
                session.start_offline_demo(
                    scenario_id=scenario.scenario_id,
                    language=lang,
                    starts_confused=scenario.starts_confused,
                )
                st.session_state["repair_input"] = (
                    scenario.suggested_repair_en if lang == "en" else scenario.suggested_repair_hi
                )
                st.rerun()

    st.divider()

    # Live Upload Section
    st.subheader(t(lang, "upload_section_title"))
    uploaded_file = st.file_uploader(
        t(lang, "upload_label"),
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=False,
    )

    if uploaded_file is not None:
        raw_bytes = uploaded_file.getvalue()
        validation = validate_uploaded_image(
            filename=uploaded_file.name,
            content_type=uploaded_file.type,
            raw_bytes=raw_bytes,
        )
        if not validation.is_valid:
            st.error(validation.error_message)
        else:
            st.image(
                validation.image_bytes,
                caption=f"{uploaded_file.name} ({validation.width}×{validation.height}px)",
                use_container_width=True,
            )
            if not config.has_api_key:
                st.warning(f"**{t(lang, 'missing_key_title')}**\n\n{t(lang, 'missing_key_body')}")
            else:
                if st.button(t(lang, "read_photo_btn"), type="primary"):
                    with st.spinner("Reading handwriting..."):
                        try:
                            provider = GeminiMathsProvider(config)
                            transcription = provider.transcribe_image(
                                image_bytes=validation.image_bytes,
                                mime_type=validation.mime_type,
                                lang=lang,
                            )
                            session.load_live_transcription(transcription, language=lang)
                            st.session_state.pop("repair_input", None)
                            st.rerun()
                        except TutorAIError as err:
                            st.error(str(err))

    # Active Tutoring Workspace
    if session.transcription is not None:
        st.divider()
        if session.is_offline_demo:
            st.warning(t(lang, "offline_badge"))
        else:
            st.success(t(lang, "live_badge"))

        _render_progress_bar(session, lang)
        st.write("")

        # Stage 1: Transcription Confirmation / Editing (for live uploads)
        if not session.is_offline_demo:
            with st.expander(t(lang, "confirm_header"), expanded=(session.stage == "read")):
                st.caption(t(lang, "confirm_help"))
                if session.transcription.has_uncertain_items:
                    st.warning(t(lang, "uncertain_warning"))
                    for step in session.transcription.steps:
                        if step.uncertain and step.uncertainty_note:
                            st.caption(f"• Step {step.step_number}: {step.uncertainty_note}")

                edited_question = st.text_input(
                    t(lang, "question_input_label"),
                    value=session.confirmed_question,
                )
                default_steps_text = "\n".join(
                    f"{s.step_number}. {s.expression}" for s in session.confirmed_steps
                )
                edited_steps_text = st.text_area(
                    t(lang, "steps_input_label"),
                    value=default_steps_text,
                    height=140,
                )

                if st.button(t(lang, "find_wobble_btn"), type="primary"):
                    parsed = parse_edited_steps(edited_steps_text)
                    if not edited_question.strip() or not parsed:
                        st.error("Please enter both the question and at least one mathematical step.")
                    elif not config.has_api_key:
                        st.warning(t(lang, "missing_key_body"))
                    else:
                        with st.spinner("Checking transitions between steps..."):
                            try:
                                provider = GeminiMathsProvider(config)
                                analysis = provider.find_first_wobble(
                                    question_text=edited_question.strip(),
                                    steps=parsed,
                                    lang=lang,
                                )
                                session.confirm_steps_and_set_analysis(
                                    question_text=edited_question.strip(),
                                    steps=parsed,
                                    analysis=analysis,
                                )
                                st.rerun()
                            except TutorAIError as err:
                                st.error(str(err))

        # Stage 2, 3, 4: Diagnostic Mirror & Guided Repair
        if session.analysis is not None:
            st.subheader(t(lang, "wobble_header"))
            st.markdown(f"**{t(lang, 'question_input_label')}:** `{session.confirmed_question}`")
            _render_steps_with_highlight(session, lang)

            analysis = session.analysis
            if analysis.status == "no_error_found":
                st.success(t(lang, "no_error_title"))
                st.write(analysis.student_thinking_summary)
                st.info(f"**{t(lang, 'question_label')}:** {analysis.guiding_question}")
            elif analysis.status == "ambiguous_work":
                st.warning(t(lang, "ambiguous_title"))
                st.write(analysis.student_thinking_summary)
                st.info(f"**{t(lang, 'question_label')}:** {analysis.guiding_question}")
            else:
                wobble_num = analysis.first_wobble_step or 1
                st.markdown(
                    f"**{t(lang, 'wobble_step_label')} {wobble_num}** "
                    f"({analysis.concept_tag})"
                )
                st.write(analysis.student_thinking_summary)

                st.markdown(
                    f"""
                    <div class="mirror-card">
                        <strong>💡 {t(lang, 'hint_label')}:</strong> {analysis.first_hint}<br><br>
                        <strong>❓ {t(lang, 'question_label')}:</strong> {analysis.guiding_question}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                action_cols = st.columns(2)
                with action_cols[0]:
                    if st.button(t(lang, "understand_btn"), use_container_width=True):
                        session.stage = "repair"
                        st.rerun()
                with action_cols[1]:
                    if st.button(t(lang, "confused_btn"), use_container_width=True):
                        session.mark_still_confused()
                        st.rerun()

                # Adaptive scaffolding when student clicks "I'm still confused"
                if session.confused_count > 0:
                    st.markdown(f"#### {t(lang, 'simpler_header')}")
                    st.info(
                        f"{analysis.simpler_representation}\n\n"
                        f"**{t(lang, 'smaller_q_label')}:** {analysis.smaller_question}"
                    )

                # Student Repair Input
                st.subheader(t(lang, "repair_header"))
                repair_attempt = st.text_input(
                    f"{t(lang, 'repair_input_label')} {wobble_num}",
                    key="repair_input",
                    placeholder="e.g., 2x + 6 = 14",
                )

                if st.button(t(lang, "check_repair_btn"), type="primary"):
                    if not repair_attempt.strip():
                        st.error("Please type your updated step before checking.")
                    elif session.is_offline_demo:
                        session.submit_offline_repair(repair_attempt)
                        st.rerun()
                    else:
                        if not config.has_api_key:
                            st.warning(t(lang, "missing_key_body"))
                        else:
                            with st.spinner("Checking your repaired step..."):
                                try:
                                    provider = GeminiMathsProvider(config)
                                    evaluation = provider.evaluate_repair(
                                        question_text=session.confirmed_question,
                                        steps=session.confirmed_steps,
                                        wobble_step=wobble_num,
                                        student_attempt=repair_attempt.strip(),
                                        lang=lang,
                                    )
                                    session.record_repair_evaluation(repair_attempt, evaluation)
                                    st.rerun()
                                except TutorAIError as err:
                                    st.error(str(err))

                # Show Feedback History
                if session.repair_history:
                    st.subheader(t(lang, "progress_header"))
                    for attempt_text, evaluation in reversed(session.repair_history):
                        if evaluation.is_repaired:
                            st.success(
                                f"**Your repair:** `{attempt_text}`\n\n"
                                f"{evaluation.feedback}\n\n"
                                f"**Next step:** {evaluation.next_step_prompt}"
                            )
                        else:
                            st.warning(
                                f"**Your repair:** `{attempt_text}`\n\n"
                                f"{evaluation.feedback}\n\n"
                                f"**Try again:** {evaluation.next_step_prompt}"
                            )

        if st.button(t(lang, "reset_btn")):
            st.session_state.tutor_session = TutorSession(language=lang)
            st.session_state.pop("repair_input", None)
            st.rerun()


if __name__ == "__main__":
    main()