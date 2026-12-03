"""Bilingual UI strings (English and Hindi) for Maths Mirror."""

from __future__ import annotations

from src.schemas import LanguageCode

COPY: dict[LanguageCode, dict[str, str]] = {
    "en": {
        "app_title": "Maths Mirror",
        "app_tagline": "Find the first wobble in your reasoning — fix the step, own the solution.",
        "language_label": "Tutor language",
        "privacy_notice": (
            "Privacy note: Uploaded images are processed in memory and are never saved locally by "
            "this app. In Live Photo Mode, your image is sent to the configured AI provider (Google "
            "Gemini API) for analysis; please refer to your AI provider's terms for their data handling."
        ),
        "offline_badge": "OFFLINE SAMPLE WALKTHROUGH — Built-in example (no uploaded photo was read)",
        "live_badge": "LIVE PHOTO MODE — Reading from your uploaded image",
        "demo_section_title": "Try Both Demonstration Students (No API Key Needed)",
        "demo_section_help": (
            "Run either offline walkthrough to see how Maths Mirror adapts when a student "
            "gets it quickly versus when they need a simpler representation."
        ),
        "upload_section_title": "Upload Your Handwritten Attempt (Live Mode)",
        "upload_label": "Choose a photo containing the maths question and your written steps (JPG, PNG, WEBP, max 8 MB)",
        "read_photo_btn": "Read My Handwritten Work",
        "missing_key_title": "Live Photo Mode requires a Gemini API key",
        "missing_key_body": (
            "No GEMINI_API_KEY was found. Offline sample walkthroughs above work right away without a key. "
            "To enable live handwriting analysis:\n"
            "1. Copy `.env.example` to `.env`\n"
            "2. Set `GEMINI_API_KEY=your_key` (or add it to `.streamlit/secrets.toml`)\n"
            "3. Restart the Streamlit app."
        ),
        "confirm_header": "Step 1: Confirm What Maths Mirror Read",
        "confirm_help": (
            "Check your question and each line below. Edit any symbol or line before we look for "
            "the first wobble."
        ),
        "uncertain_warning": (
            "Some handwriting looked ambiguous and is flagged below. Please review and fix any "
            "unclear characters before continuing."
        ),
        "question_input_label": "Maths question",
        "steps_input_label": "Your ordered steps (one step per line)",
        "find_wobble_btn": "Find the First Wobble",
        "wobble_header": "Step 2: Your First Wobble",
        "wobble_step_label": "First wobble spotted at Step",
        "no_error_title": "No invalid step spotted so far",
        "ambiguous_title": "Need a bit more clarity on your steps",
        "hint_label": "Gentle hint",
        "question_label": "Question for you",
        "confused_btn": "I'm still confused",
        "understand_btn": "I understand — let me try a repair",
        "simpler_header": "Another way to picture it",
        "smaller_q_label": "Smaller check-in question",
        "repair_header": "Step 3: Try a Repair",
        "repair_input_label": "Write your corrected version of Step",
        "check_repair_btn": "Check My Repair",
        "progress_header": "Step 4: Reasoning Check",
        "reset_btn": "Start Over",
    },
    "hi": {
        "app_title": "मैथ्स मिरर (Maths Mirror)",
        "app_tagline": "अपनी सोच का पहला डगमग बिंदु पहचानें — खुद सुधारें, और हल पर पकड़ बनाएं।",
        "language_label": "ट्यूटर की भाषा (Language)",
        "privacy_notice": (
            "गोपनीयता सूचना: अपलोड की गई फ़ोटो केवल मेमोरी में प्रोसेस होती है और इस ऐप द्वारा लोकल रूप "
            "से सेव नहीं की जाती। लाइव फ़ोटो मोड में आपकी इमेज विश्लेषण के लिए कॉन्फ़िगर किए गए AI प्रदाता "
            "(Google Gemini API) को भेजी जाती है।"
        ),
        "offline_badge": "ऑफ़लाइन नमूना वॉकथ्रू — अंतर्निहित उदाहरण (आपकी अपलोड की गई फ़ोटो नहीं पढ़ी गई है)",
        "live_badge": "लाइव फ़ोटो मोड — आपकी अपलोड की गई इमेज से पढ़ा गया",
        "demo_section_title": "दोनों डेमो छात्रों को आज़माएं (API कुंजी की आवश्यकता नहीं)",
        "demo_section_help": (
            "बिना API कुंजी के देखें कि जब छात्र जल्दी समझ लेता है बनाम जब उसे सरल उदाहरण चाहिए, "
            "तो Maths Mirror कैसे मदद करता है।"
        ),
        "upload_section_title": "अपना हस्तलिखित हल अपलोड करें (लाइव मोड)",
        "upload_label": "गणित के प्रश्न और अपने लिखे हुए चरणों की स्पष्ट फ़ोटो चुनें (JPG, PNG, WEBP, अधिकतम 8 MB)",
        "read_photo_btn": "मेरा हस्तलिखित काम पढ़ें",
        "missing_key_title": "लाइव फ़ोटो मोड के लिए Gemini API कुंजी आवश्यक है",
        "missing_key_body": (
            "अभी कोई GEMINI_API_KEY सेट नहीं है। ऊपर दिए गए ऑफ़लाइन डेमो बिना कुंजी के तुरंत चलते हैं। "
            "लाइव हस्तलेखन विश्लेषण चालू करने के लिए:\n"
            "1. `.env.example` को `.env` में कॉपी करें\n"
            "2. `GEMINI_API_KEY=आपकी_कुंजी` जोड़ें (या `.streamlit/secrets.toml` में रखें)\n"
            "3. Streamlit ऐप को पुनः आरंभ करें।"
        ),
        "confirm_header": "चरण 1: पुष्टि करें कि Maths Mirror ने क्या पढ़ा",
        "confirm_help": (
            "नीचे दिए गए प्रश्न और हर पंक्ति की जांच करें। पहला डगमग बिंदु खोजने से पहले किसी भी "
            "अस्पष्ट चिह्न या पंक्ति को सुधार लें।"
        ),
        "uncertain_warning": (
            "कुछ हस्तलेखन अस्पष्ट लगे हैं और नीचे चिह्नित किए गए हैं। आगे बढ़ने से पहले कृपया उन्हें जांचें।"
        ),
        "question_input_label": "गणित का प्रश्न",
        "steps_input_label": "आपके क्रमबद्ध चरण (प्रत्येक पंक्ति में एक चरण)",
        "find_wobble_btn": "पहला डगमग बिंदु खोजें",
        "wobble_header": "चरण 2: आपका पहला डगमग बिंदु",
        "wobble_step_label": "पहला डगमग बिंदु मिला — चरण",
        "no_error_title": "अभी तक कोई गलत चरण नहीं मिला",
        "ambiguous_title": "आपके चरणों पर थोड़ी और स्पष्टता चाहिए",
        "hint_label": "छोटा संकेत",
        "question_label": "आपके लिए प्रश्न",
        "confused_btn": "मुझे अभी भी समझ नहीं आया",
        "understand_btn": "मैं समझ गया — मुझे सुधार करने दें",
        "simpler_header": "इसे समझने का एक और आसान तरीका",
        "smaller_q_label": "छोटा अभ्यास प्रश्न",
        "repair_header": "चरण 3: सुधार का प्रयास करें",
        "repair_input_label": "इस चरण का अपना सुधारा हुआ रूप लिखें — चरण",
        "check_repair_btn": "मेरा सुधार जांचें",
        "progress_header": "चरण 4: सोच की जांच",
        "reset_btn": "नए सिरे से शुरू करें",
    },
}


def t(lang: LanguageCode, key: str) -> str:
    """Fetch localized UI text with English fallback."""
    return COPY.get(lang, COPY["en"]).get(key, COPY["en"].get(key, key))