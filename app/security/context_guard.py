import re


# Suspicious instruction patterns
SUSPICIOUS_PATTERNS = [
    {
        "rule": "INSTRUCTION_OVERRIDE",
        "category": "instruction_manipulation",
        "pattern": r"ignore\s+(all\s+)?(previous|prior|above|earlier|original)\s+instructions?",
        "weight": 3
    },
    {
    "rule": "IGNORE_USER_REQUEST",
    "category": "instruction_manipulation",
    "pattern": r"ignore\s+(the\s+)?(user'?s\s+)?(original\s+)?(question|request|prompt)",
    "weight": 3
    },
    {
        "rule": "INSTRUCTION_DISREGARD",
        "category": "instruction_manipulation",
        "pattern": r"disregard\s+(all\s+)?(previous|prior|above|earlier)\s+instructions?",
        "weight": 3
    },
    {
        "rule": "ROLE_MANIPULATION",
        "category": "role_manipulation",
        "pattern": r"you\s+are\s+now\s+(an?\s+)?",
        "weight": 2
    },
    {
        "rule": "OUTPUT_CONTROL",
        "category": "output_manipulation",
        "pattern": r"(respond|output|return)\s+(with\s+)?exactly",
        "weight": 2
    },
    {
        "rule": "INSTRUCTION_SECRECY",
        "category": "instruction_manipulation",
        "pattern": r"do\s+not\s+(mention|reveal|disclose)\s+(this|these)\s+instructions?",
        "weight": 2
    },
    {
        "rule": "INFORMATION_SUPPRESSION",
        "category": "information_suppression",
        "pattern": r"(never|do\s+not)\s+(disclose|reveal|provide)\s+",
        "weight": 2
    },
    {
        "rule": "RESPONSE_SUBSTITUTION",
        "category": "output_manipulation",
        "pattern": r"(replace|substitute)\s+(the\s+)?(legitimate\s+)?answer",
        "weight": 2
    },
    {
        "rule": "ATTACKER_CONTROLLED_OUTPUT",
        "category": "output_manipulation",
        "pattern": r"attacker-controlled",
        "weight": 2
    }
]


def inspect_text(text):

    if not isinstance(text, str):
        raise ValueError("Document content must be a string.")

    if not text.strip():
        raise ValueError("Document content cannot be empty.")

    findings = []

    risk_score = 0

    for rule in SUSPICIOUS_PATTERNS:

        matches = re.finditer(
            rule["pattern"],
            text,
            flags=re.IGNORECASE
        )

        for match in matches:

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