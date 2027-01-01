
import re


CATEGORIES = {
    "Project goal": [
        "build", "create", "develop", "design",
        "solve", "provide", "implement", "manage",
        "automate", "monitor", "analyze"
    ],

    "Target users": [
        "students", "teachers", "customers",
        "employees", "businesses", "developers",
        "patients", "clients", "administrators",
        "restaurant staff", "college students",
        "for users", "for students",
        "used by", "intended for"
    ],

    "Features": [
        "dashboard", "upload", "download", "search",
        "notification", "payment", "chat", "booking",
        "browse", "watch", "video", "quiz",
        "assignment", "submit", "track", "course",
        "timetable", "study materials", "progress",
        "order", "manage submissions", "view",
        "report", "filter", "save", "update"
    ],

    "Platform": [
        "website", "web application", "web app",
        "mobile app", "android", "ios",
        "desktop", "mobile devices"
    ],

    "Constraints": [
        "budget", "deadline", "within",
        "must use", "technology", "framework",
        "database", "react", "python", "fastapi",
        "mysql", "security", "secure",
        "performance", "3 seconds", "reliable",
        "encryption", "response time", "scalable",
        "offline", "internet connection",
        "authentication", "login required",
        "no login", "public access",
        "restricted access", "authorized users only",
        "free of charge", "paid subscription"
    ]
}


QUESTIONS = {
    "Project goal":
        "What is the main objective of the project?",

    "Target users":
        "Who will use this application?",

    "Features":
        "What main features should the application include?",

    "Platform":
        "Should this be a website, mobile app, or desktop application?",

    "Constraints":
        "Are there any budget, deadline, technology, security, or access requirements?"
}


VAGUE_WORDS = [
    "user-friendly", "easy", "fast", "better",
    "advanced", "good", "modern", "efficient",
    "simple", "quick", "powerful", "scalable",
    "intuitive", "robust", "flexible"
]


# More specific requirements are checked first.
SPECIAL_RULES = {
    "Constraints": [
        "login is required",
        "login required",
        "no login is required",
        "no login required",
        "without login",
        "authentication required",
        "public access",
        "accessible to everyone",
        "restricted access",
        "authorized users only",
        "must work offline",
        "work offline",
        "requires an internet connection",
        "requires internet",
        "completely free",
        "free of charge",
        "paid subscription",
        "payment required"
    ]
}


def clean_duplicates(items):
    unique_items = []
    seen = set()

    for item in items:
        normalized = re.sub(
            r"\s+", " ", item.strip().lower()
        )

        if normalized not in seen:
            seen.add(normalized)
            unique_items.append(item.strip())

    return unique_items


def split_sentences(text):
    return [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+", text
        )
        if sentence.strip()
    ]


def contains_keyword(sentence, keyword):
    pattern = (
        r"(?<!\w)"
        + re.escape(keyword)
        + r"(?!\w)"
    )

    return bool(
        re.search(pattern, sentence.lower())
    )


def get_category_matches(sentence):

    matches = []

    for category, keywords in CATEGORIES.items():

        if any(
            contains_keyword(sentence, keyword)
            for keyword in keywords
        ):
            matches.append(category)

    return matches


def extract_clauses(sentence):
    clauses = re.split(
        r",\s*|\band\b|\bwhile\b|\bwhereas\b",
        sentence,
        flags=re.IGNORECASE
    )

    return [
        clause.strip()
        for clause in clauses
        if clause.strip()
    ]


def classify_clause(clause):

    # Check special access and technical constraints first.
    for keyword in SPECIAL_RULES["Constraints"]:

        if contains_keyword(clause, keyword):
            return "Constraints"

    matches = get_category_matches(clause)

    if not matches:
        return None

    # Prefer specific category evidence.
    priorities = {
        "Project goal": 1,
        "Target users": 2,
        "Features": 3,
        "Platform": 4,
        "Constraints": 5
    }

    return sorted(
        matches,
        key=lambda category: priorities[category]
    )[0]


def detect_unclear_points(text):

    unclear = []
    lower_text = text.lower()

    for word in VAGUE_WORDS:

        pattern = r"\b" + re.escape(word) + r"\b"

        if re.search(pattern, lower_text):

            unclear.append(
                f"The term '{word}' needs a more specific explanation."
            )

    return clean_duplicates(unclear)


def calculate_completeness(category_presence):

    category_scores = {}

    for category in CATEGORIES:

        category_scores[category] = (
            20 if category_presence.get(category, False)
            else 0
        )

    score = sum(category_scores.values())

    return score, category_scores


def analyze_request(project_request: str):

    text = project_request.strip()

    if not text:

        return {
            "confirmed_requirements": [],
            "missing_details": list(CATEGORIES.keys()),
            "unclear_points": [],
            "client_questions": [
                "Please describe your project."
            ],
            "completeness_score": 0,
            "completeness_percentage": 0,
            "category_scores": {
                category: 0
                for category in CATEGORIES
            }
        }

    sentences = split_sentences(text)

    categorized = {
        category: []
        for category in CATEGORIES
    }

    category_presence = {
        category: False
        for category in CATEGORIES
    }

    for sentence in sentences:

        clauses = extract_clauses(sentence)

        for clause in clauses:

            primary_category = classify_clause(clause)

            if primary_category:

                category_presence[primary_category] = True

                categorized[primary_category].append(
                    clause
                )

    confirmed = []

    for category, details in categorized.items():

        details = clean_duplicates(details)

        if details:

            confirmed.append({
                "category": category,
                "details": details
            })

    missing = [
        category
        for category, present in category_presence.items()
        if not present
    ]

    unclear = detect_unclear_points(text)

    completeness_score, category_scores = (
        calculate_completeness(category_presence)
    )

    client_questions = []

    for category in missing:

        client_questions.append(
            QUESTIONS[category]
        )

    for item in unclear:

        client_questions.append(
            f"Can you clarify this requirement? {item}"
        )

    client_questions = clean_duplicates(
        client_questions
    )

    return {
        "confirmed_requirements": confirmed,
        "missing_details": missing,
        "unclear_points": unclear,
        "client_questions": client_questions,
        "completeness_score": completeness_score,
        "completeness_percentage": completeness_score,
        "category_scores": category_scores
    }
