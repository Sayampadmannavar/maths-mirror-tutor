"""Offline sample walkthroughs for both demonstration students (no API key required)."""

from __future__ import annotations

from dataclasses import dataclass
from src.schemas import (
    LanguageCode,
    RepairEvaluation,
    TranscribedStep,
    TranscriptionResult,
    WobbleAnalysis,
)


@dataclass(frozen=True)
class OfflineDemoScenario:
    """Complete offline walkthrough profile for demonstration without an API key."""

    scenario_id: str
    label_en: str
    label_hi: str
    description_en: str
    description_hi: str
    suggested_repair_en: str
    suggested_repair_hi: str
    starts_confused: bool


OFFLINE_SCENARIOS: dict[str, OfflineDemoScenario] = {
    "gets_it_quickly": OfflineDemoScenario(
        scenario_id="gets_it_quickly",
        label_en="Demo Student 1: Gets it quickly",
        label_hi="डेमो छात्र 1: जल्दी समझ लेता है",
        description_en=(
            "Offline sample walkthrough: Student spots the distributive error after one gentle "
            "hint and enters the repaired Step 2."
        ),
        description_hi=(
            "ऑफ़लाइन नमूना वॉकथ्रू: छात्र एक छोटे संकेत के बाद वितरण नियम की त्रुटि पकड़ लेता है "
            "और सही चरण 2 लिखता है।"
        ),
        suggested_repair_en="2x + 6 = 14",
        suggested_repair_hi="2x + 6 = 14",
        starts_confused=False,
    ),
    "needs_another_explanation": OfflineDemoScenario(
        scenario_id="needs_another_explanation",
        label_en="Demo Student 2: Needs another explanation",
        label_hi="डेमो छात्र 2: एक और सरल व्याख्या चाहिए",
        description_en=(
            "Offline sample walkthrough: Student clicks 'I'm still confused', and the tutor "
            "switches to a concrete two-bag visual model with a smaller question."
        ),
        description_hi=(
            "ऑफ़लाइन नमूना वॉकथ्रू: छात्र 'मुझे अभी भी समझ नहीं आया' चुनता है, और ट्यूटर "
            "एक सरल ठोस उदाहरण और छोटे प्रश्न पर जाता है।"
        ),
        suggested_repair_en="2x + 6 = 14",
        suggested_repair_hi="2x + 6 = 14",
        starts_confused=True,
    ),
}


def get_offline_transcription(lang: LanguageCode = "en") -> TranscriptionResult:
    """Return the fixed offline sample question and 4-step student attempt."""
    clarity = (
        "Offline sample walkthrough (loaded from built-in example, not from an uploaded photo)."
        if lang == "en"
        else "ऑफ़लाइन नमूना वॉकथ्रू (यह अंतर्निहित उदाहरण है, अपलोड की गई फ़ोटो से नहीं पढ़ा गया है)।"
    )
    return TranscriptionResult(
        question_text="Solve 2(x + 3) = 14",
        question_uncertain=False,
        steps=[
            TranscribedStep(step_number=1, expression="2(x + 3) = 14"),
            TranscribedStep(step_number=2, expression="2x + 3 = 14"),
            TranscribedStep(step_number=3, expression="2x = 11"),
            TranscribedStep(step_number=4, expression="x = 5.5"),
        ],
        overall_clarity_note=clarity,
    )


def get_offline_wobble_analysis(lang: LanguageCode = "en") -> WobbleAnalysis:
    """Return the first-wobble diagnosis on Step 2 without revealing the answer."""
    if lang == "hi":
        return WobbleAnalysis(
            status="wobble_found",
            first_wobble_step=2,
            concept_tag="वितरण नियम (Distributive Property)",
            student_thinking_summary=(
                "आपने Step 1 में समीकरण बिल्कुल सही लिखा है, और Step 3 व Step 4 में आपने अपनी ही "
                "Step 2 की लाइन को आगे सही तरीके से हल किया है। सोच में पहला छोटा बदलाव Step 2 में हुआ है।"
            ),
            first_hint=(
                "कोष्ठक (brackets) के बाहर लिखा 2, अंदर मौजूद दोनों पदों (x और 3) के साथ गुणा होता है—"
                "केवल पहले पद के साथ नहीं।"
            ),
            guiding_question=(
                "जब आप बाहर वाले 2 को कोष्ठक के अंदर x और 3 दोनों से गुणा करेंगे, तो बाईं ओर (LHS) नया व्यंजक क्या बनेगा?"
            ),
            simpler_representation=(
                "इसे दो एक जैसे पैकेट की तरह सोचें: 2(x + 3) का मतलब है (x + 3) + (x + 3)।\n"
                "पहले पैकेट में एक x और 3 कंचे हैं, और दूसरे पैकेट में भी एक x और 3 कंचे हैं।"
            ),
            smaller_question=(
                "अगर आपके पास दो पैकेट हैं और हर पैकेट में 3 कंचे हैं, तो कुल कितने कंचे होंगे?"
            ),
        )

    return WobbleAnalysis(
        status="wobble_found",
        first_wobble_step=2,
        concept_tag="Distributive Property",
        student_thinking_summary=(
            "You copied the equation accurately in Step 1, and your algebra in Steps 3 and 4 "
            "actually follows your own Step 2 consistently. The first wobble happens right at Step 2."
        ),
        first_hint=(
            "Look closely at the 2 outside the parentheses in 2(x + 3): multiplying across a bracket "
            "applies to every term inside, not just the first term."
        ),
        guiding_question=(
            "What does the left-hand side become when the outside 2 multiplies both x and 3?"
        ),
        simpler_representation=(
            "Picture 2(x + 3) as two identical gift bags: (x + 3) + (x + 3).\n"
            "Bag 1 has one x and 3 coins. Bag 2 also has one x and 3 coins."
        ),
        smaller_question=(
            "If you open both bags together, how many total coins do you have alongside the 2x?"
        ),
    )


def evaluate_offline_repair(
    student_attempt: str,
    lang: LanguageCode = "en",
) -> RepairEvaluation:
    """Deterministic evaluator for the offline sample walkthrough."""
    normalized = "".join(student_attempt.lower().split())
    accepted_forms = {
        "2x+6=14",
        "14=2x+6",
        "2*x+6=14",
        "2(x)+2(3)=14",
        "2x+6",
    }

    if normalized in accepted_forms:
        if lang == "hi":
            return RepairEvaluation(
                is_repaired=True,
                feedback=(
                    "बहुत बढ़िया! आपने बाहर वाले 2 को x और 3 दोनों से गुणा करके Step 2 को बिल्कुल सही "
                    "सुधार लिया है।"
                ),
                next_step_prompt=(
                    "अब इस नई समीकरण का उपयोग करके अगला चरण लिखें—आप 6 को दूसरी तरफ कैसे ले जाएंगे?"
                ),
            )
        return RepairEvaluation(
            is_repaired=True,
            feedback=(
                "Nice work! You distributed the 2 across both x and 3, so Step 2 is solid now."
            ),
            next_step_prompt=(
                "Using your repaired equation, what will your very next step be to isolate 2x?"
            ),
        )

    if "2x+3" in normalized:
        if lang == "hi":
            return RepairEvaluation(
                is_repaired=False,
                feedback=(
                    "आपने x को 2 से गुणा किया है, जो अच्छा है, लेकिन + 3 अभी भी बिना गुणा हुए रह गया है।"
                ),
                next_step_prompt="2 × 3 का मान निकालकर बाईं ओर को फिर से लिखने का प्रयास करें।",
            )
        return RepairEvaluation(
            is_repaired=False,
            feedback=(
                "You multiplied x by 2, which is a great start, but the + 3 inside the bracket still "
                "hasn't been multiplied by 2."
            ),
            next_step_prompt="Try rewriting the equation after multiplying 2 by 3 as well.",
        )

    if lang == "hi":
        return RepairEvaluation(
            is_repaired=False,
            feedback=(
                "अच्छा प्रयास! याद रखें कि हमें अभी सिर्फ Step 2 लिखना है—बाईं ओर 2(x + 3) को खोलें "
                "और दाईं ओर = 14 रखें।"
            ),
            next_step_prompt="बाईं ओर 2(x + 3) को विस्तार करके पूरी समीकरण लिखें।",
        )
    return RepairEvaluation(
        is_repaired=False,
        feedback=(
            "Good try! Let's focus just on rewriting Step 2: expand 2(x + 3) on the left while "
            "keeping = 14 on the right."
        ),
        next_step_prompt="Write out the updated Step 2 equation and check again.",
    )