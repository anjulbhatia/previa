"""
NutriRisk Bridge - culturally appropriate, choice-based message templates.

Principles
----------
- Choice, not coercion: every invitation offers a meaningful choice.
- Caregiver-friendly wording for children.
- Plain language, no clinical jargon in outreach copy.
- English and Hindi at minimum; templates are data, easy to extend.

The clinical pathway text lives in the engine; these are *engagement* messages.
"""

from __future__ import annotations

LANGUAGES = {
    "en": "English",
    "hi": "हिन्दी (Hindi)",
}

# --------------------------------------------------------------------------- #
# Invitation messages, keyed by [audience][risk_level][language]
# audience: "caregiver" (child) | "adult"
# --------------------------------------------------------------------------- #
INVITATIONS = {
    "caregiver": {
        "high": {
            "en": (
                "Namaste {name}'s family. Our records show {name} may benefit from a "
                "Well-Child Visit soon to check growth and nutrition. {reason} "
                "Would you like us to help you book a convenient visit? You can say "
                "yes, ask for another time, or decline - the choice is yours."
            ),
            "hi": (
                "नमस्ते {name} के परिवार। हमारे रिकॉर्ड के अनुसार {name} को वृद्धि और "
                "पोषण की जाँच के लिए जल्द एक वेल-चाइल्ड विज़िट से लाभ हो सकता है। {reason} "
                "क्या आप चाहेंगे कि हम आपके लिए सुविधाजनक समय पर विज़िट बुक करने में मदद करें? "
                "आप हाँ कह सकते हैं, दूसरा समय माँग सकते हैं, या मना कर सकते हैं - चुनाव आपका है।"
            ),
        },
        "moderate": {
            "en": (
                "Namaste {name}'s family. A Well-Child Visit would help keep {name}'s "
                "growth and diet on track. {reason} Would you like to schedule one at a "
                "time that suits your family?"
            ),
            "hi": (
                "नमस्ते {name} के परिवार। एक वेल-चाइल्ड विज़िट से {name} की वृद्धि और "
                "आहार बेहतर बना रहेगा। {reason} क्या आप अपने परिवार के अनुकूल समय पर "
                "विज़िट तय करना चाहेंगे?"
            ),
        },
        "low": {
            "en": (
                "Namaste {name}'s family. {name}'s care looks up to date. If you would "
                "like a routine growth and nutrition check, we are happy to help you book one."
            ),
            "hi": (
                "नमस्ते {name} के परिवार। {name} की देखभाल अद्यतन लगती है। यदि आप नियमित "
                "वृद्धि और पोषण जाँच चाहते हैं, तो हम बुकिंग में मदद करने के लिए तैयार हैं।"
            ),
        },
    },
    "adult": {
        "high": {
            "en": (
                "Namaste {name}. Our records suggest a comprehensive health screening "
                "could be valuable for you soon. {reason} Would you like us to help you "
                "book a screening at a time and place that suits you? You may also ask "
                "for more information or decline."
            ),
            "hi": (
                "नमस्ते {name}। हमारे रिकॉर्ड बताते हैं कि आपके लिए जल्द एक व्यापक स्वास्थ्य "
                "जाँच उपयोगी हो सकती है। {reason} क्या आप चाहेंगे कि हम आपके अनुकूल समय और "
                "स्थान पर जाँच बुक करने में मदद करें? आप अधिक जानकारी माँग सकते हैं या मना कर सकते हैं।"
            ),
        },
        "moderate": {
            "en": (
                "Namaste {name}. A routine comprehensive screening would help keep your "
                "health on track. {reason} Would you like to schedule one when convenient?"
            ),
            "hi": (
                "नमस्ते {name}। एक नियमित व्यापक जाँच आपके स्वास्थ्य को बेहतर बनाए रखने में "
                "मदद करेगी। {reason} क्या आप सुविधा के अनुसार जाँच तय करना चाहेंगे?"
            ),
        },
        "low": {
            "en": (
                "Namaste {name}. Your screening looks up to date. If you would like a "
                "routine check, we are happy to help you book one."
            ),
            "hi": (
                "नमस्ते {name}। आपकी जाँच अद्यतन लगती है। यदि आप नियमित जाँच चाहते हैं, "
                "तो हम बुकिंग में मदद करने के लिए तैयार हैं।"
            ),
        },
    },
}

# Short reason snippets the engine can inject into {reason}, per language.
REASON_SNIPPETS = {
    "low_dds": {
        "en": "The diet includes few food groups, which can affect nutrient intake.",
        "hi": "आहार में कम खाद्य समूह हैं, जिससे पोषक तत्वों की प्राप्ति प्रभावित हो सकती है।",
    },
    "overdue": {
        "en": "The last preventive visit is overdue.",
        "hi": "पिछली निवारक विज़िट का समय बीत चुका है।",
    },
    "weight": {
        "en": "Weight and waist measures suggest a metabolic risk to review.",
        "hi": "वज़न और कमर के माप से चयापचय जोखिम की समीक्षा आवश्यक लगती है।",
    },
    "family_history": {
        "en": "Family history adds to the benefit of an early check.",
        "hi": "पारिवारिक इतिहास के कारण जल्दी जाँच का लाभ बढ़ता है।",
    },
}


def build_message(
    audience: str,
    risk_level: str,
    language: str,
    name: str,
    reason: str = "",
) -> str:
    """Render a choice-based invitation message.

    Parameters
    ----------
    audience: "caregiver" or "adult"
    risk_level: "low" | "moderate" | "high"
    language: "en" or "hi"
    name: person's name (used in salutation)
    reason: a plain-language reason snippet (see REASON_SNIPPETS)
    """
    audience = audience if audience in INVITATIONS else "adult"
    risk_level = risk_level if risk_level in ("low", "moderate", "high") else "moderate"
    language = language if language in LANGUAGES else "en"

    template = INVITATIONS[audience][risk_level][language]
    return template.format(name=name, reason=reason).strip()


def reasons_for(names: list[str], language: str = "en") -> str:
    """Join multiple reason snippets for a given language."""
    snippets = [REASON_SNIPPETS[n][language] for n in names if n in REASON_SNIPPETS]
    return " ".join(snippets)


if __name__ == "__main__":
    print(build_message(
        "caregiver", "high", "en", "Aarav",
        reasons_for(["low_dds", "overdue"], "en"),
    ))
    print()
    print(build_message(
        "adult", "high", "hi", "Sunita",
        reasons_for(["weight", "family_history"], "hi"),
    ))
