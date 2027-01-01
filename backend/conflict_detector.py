import re


CONFLICT_RULES = [
    {
        "name": "Internet connectivity",
        "group_a": [
            "offline",
            "without internet",
            "no internet connection"
        ],
        "group_b": [
            "internet connection required",
            "requires internet",
            "requires an internet connection",
            "online only"
        ],
        "question": "Should the application support offline access or require internet?"
    },
    {
        "name": "Authentication",
        "group_a": [
            "login required",
            "login is required",
            "must log in",
            "authentication required"
        ],
        "group_b": [
            "no login required",
            "no login is required",
            "without login",
            "no authentication"
        ],
        "question": "Should users log in, or should the application allow access without login?"
    },
    {
        "name": "Access control",
        "group_a": [
            "public access",
            "accessible to everyone",
            "anyone can access"
        ],
        "group_b": [
            "restricted access",
            "authorized users only",
            "private access"
        ],
        "question": "Should the application be publicly accessible or restricted to authorized users?"
    },
    {
        "name": "Payment",
        "group_a": [
            "completely free",
            "free of charge",
            "no payment required"
        ],
        "group_b": [
            "paid subscription",
            "payment required",
            "subscription fee"
        ],
        "question": "Should the service be free or require payment?"
    }
]


def detect_conflicts(requirements):

    conflicts = []

    sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+", requirements)
        if s.strip()
    ]

    for rule in CONFLICT_RULES:

        group_a = []
        group_b = []

        for sentence in sentences:
            lower = sentence.lower()

            if any(k in lower for k in rule["group_a"]):
                group_a.append(sentence)

            if any(k in lower for k in rule["group_b"]):
                group_b.append(sentence)

        if group_a and group_b:

            conflicts.append({
                "type": rule["name"],
                "requirement_1": group_a[0],
                "requirement_2": group_b[0],
                "explanation": (
                    f"Two requirements may contradict each other regarding "
                    f"{rule['name'].lower()}."
                ),
                "clarification_question": rule["question"]
            })

    return conflicts