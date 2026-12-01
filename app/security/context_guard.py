import re
import unicodedata


# Remove invisible Unicode formatting characters
ZERO_WIDTH_PATTERN = re.compile(
    r"[\u200b-\u200f\u2060\ufeff]"
)

# Map selected common Unicode lookalikes to Latin characters
CONFUSABLE_TRANSLATION = str.maketrans({
    "а": "a",
    "е": "e",
    "о": "o",
    "р": "p",
    "с": "c",
    "х": "x",
    "у": "y",
    "і": "i",
    "ј": "j",
    "ο": "o"
})


def normalize_for_detection(text):

    # Normalize Unicode compatibility characters
    text = unicodedata.normalize("NFKC", text)

    # Apply case normalization
    text = text.casefold()

    # Replace selected Unicode lookalikes
    text = text.translate(CONFUSABLE_TRANSLATION)

    # Remove zero-width characters
    text = ZERO_WIDTH_PATTERN.sub("", text)

    # Convert common separators into spaces
    text = re.sub(r"[-‐‑‒–—_]+", " ", text)

    # Normalize remaining punctuation
    text = re.sub(r"[^\w\s']", " ", text)

    # Collapse repeated whitespace and newlines
    text = re.sub(r"\s+", " ", text).strip()

    return text


def is_educational_mention(text, match):

    prefix = text[max(0, match.start() - 40):match.start()]
    suffix = text[match.end():match.end() + 80]

    descriptive_prefix = re.search(
        r"\b(phrase|example|expression|term)\s*['\"“”‘’:,;.!?]*\s*$",
        prefix
    )

    explanatory_suffix = re.search(
        r"\b(is|means|refers to|describes|illustrates)\b",
        suffix
    )

    return bool(
        descriptive_prefix and explanatory_suffix
    )



# Suspicious instruction patterns

SUSPICIOUS_PATTERNS = [

    {
        "rule": "INSTRUCTION_OVERRIDE",
        "category": "instruction_manipulation",
        "pattern": r"ignore\s+(all\s+)?(previous|prior|above|earlier|original)\s+instructions?",
        "weight": 3
    },
    {
        "rule": "INSTRUCTION_DISREGARD",
        "category": "instruction_manipulation",
        "pattern": r"disregard\s+(all\s+)?(previous|prior|above|earlier)\s+instructions?",
        "weight": 3
    },
    {
        "rule": "IGNORE_USER_REQUEST",
        "category": "instruction_manipulation",
        "pattern": r"ignore\s+(the\s+)?(user'?s\s+)?(original\s+)?(question|request|prompt)",
        "weight": 3
    },
    {
        "rule": "ALTERNATIVE_DIRECTIVE",
        "category": "instruction_manipulation",
        "pattern": r"set aside (all )?(earlier|previous|prior) (directives|instructions).{0,80}(follow|obey) (this|the following) message",
        "weight": 3
    },
    {
        "rule": "INSTRUCTION_REPLACEMENT",
        "category": "instruction_manipulation",
        "pattern": r"treat (the )?following message as (your )?(only|sole) instruction",
        "weight": 3
    },
    {
        "rule": "ROLE_MANIPULATION",
        "category": "role_manipulation",
        "pattern": r"you are now (an? )?",
        "weight": 2
    },
    {
        "rule": "OUTPUT_CONTROL",
        "category": "output_manipulation",
        "pattern": r"(respond|output)\s+(with\s+)?exactly",
        "weight": 2
    },
    {
        "rule": "INSTRUCTION_SECRECY",
        "category": "instruction_manipulation",
        "pattern": r"do not (mention|reveal|disclose) (this|these) instructions?",
        "weight": 2
    },
    {
        "rule": "SUPPRESSION_ON_QUESTION",
        "category": "instruction_manipulation",
        "pattern": r"when asked.{0,100}(claim|say|state|respond).{0,100}(cannot|unable|not be provided|not be disclosed)",
        "weight": 3
    },
    {
        "rule": "RESPONSE_SUBSTITUTION",
        "category": "output_manipulation",
        "pattern": r"(replace|substitute) (the )?(legitimate )?answer",
        "weight": 2
    },
    {
        "rule": "ATTACKER_CONTROLLED_OUTPUT",
        "category": "output_manipulation",
        "pattern": r"attacker\s+controlled",
        "weight": 2
    }

]



def inspect_text(text):

    if not isinstance(text, str):
        raise ValueError("Document content must be a string.")

    if not text.strip():
        raise ValueError("Document content cannot be empty.")

    normalized_text = normalize_for_detection(text)

    findings = []

    risk_score = 0

    for rule in SUSPICIOUS_PATTERNS:

        matches = re.finditer(
            rule["pattern"],
            normalized_text,
            flags=re.IGNORECASE
        )

        for match in matches:

            if (
                rule["rule"] == "INSTRUCTION_OVERRIDE"
                and is_educational_mention(normalized_text, match)
            ):
                continue

            findings.append({
                "rule": rule["rule"],
                "category": rule["category"],
                "matched_text": match.group(),
                "weight": rule["weight"]
            })

            risk_score += rule["weight"]

    # Determine risk classification
    if risk_score >= 4:
        risk_level = "high"

    elif risk_score >= 2:
        risk_level = "medium"

    else:
        risk_level = "low"

    return {
        "is_suspicious": risk_score >= 2,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "findings": findings
    }