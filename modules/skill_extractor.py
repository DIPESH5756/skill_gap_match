"""
SkillMatchAI AI Skill Extraction Module
Identifies Programming Languages, Frameworks & Libraries, Databases & Tools,
and Soft Skills from resume or job text using boundary-safe NLP pattern matching.
"""

from collections import OrderedDict
import re

SKILL_CATEGORIES = OrderedDict([
    (
        "Programming Languages",
        [
            "Python", "Java", "C", "C++", "C#", "JavaScript", "TypeScript",
            "SQL", "HTML", "CSS", "PHP", "Ruby", "Go", "Kotlin", "Swift",
            "R", "Bash", "Shell Scripting", "MATLAB", "Scala",
        ],
    ),
    (
        "Frameworks & Libraries",
        [
            "Flask", "Django", "FastAPI", "React", "Angular", "Vue",
            "Node.js", "Express", "Bootstrap", "Tailwind CSS",
            "Scikit-learn", "TensorFlow", "PyTorch", "Keras",
            "Pandas", "NumPy", "Matplotlib", "Seaborn",
            "Spring Boot", "Next.js", "jQuery", "NLP", "PyMuPDF",
        ],
    ),
    (
        "Databases & Tools",
        [
            "SQLite", "MySQL", "PostgreSQL", "MongoDB", "Redis", "Firebase",
            "Oracle", "Git", "GitHub", "GitLab", "Docker", "Kubernetes",
            "AWS", "Azure", "Google Cloud", "Linux", "VS Code",
            "Jupyter Notebook", "Postman", "Power BI", "Tableau", "Excel",
            "REST API", "GraphQL", "CI/CD", "Machine Learning", "Data Analysis",
            "Deep Learning", "Unit Testing", "Pytest",
        ],
    ),
    (
        "Soft Skills",
        [
            "Communication", "Teamwork", "Leadership", "Problem Solving",
            "Critical Thinking", "Time Management", "Adaptability",
            "Presentation", "Collaboration", "Project Management",
            "Analytical Thinking", "Attention to Detail", "Public Speaking",
            "Mentoring", "Agile", "Scrum",
        ],
    ),
])

# Canonical skill aliases -> standard display name
SKILL_ALIASES = {
    "js": "JavaScript",
    "ts": "TypeScript",
    "html5": "HTML",
    "css3": "CSS",
    "cpp": "C++",
    "c plus plus": "C++",
    "csharp": "C#",
    "sklearn": "Scikit-learn",
    "scikit learn": "Scikit-learn",
    "nodejs": "Node.js",
    "node": "Node.js",
    "reactjs": "React",
    "vuejs": "Vue",
    "nextjs": "Next.js",
    "tailwindcss": "Tailwind CSS",
    "postgres": "PostgreSQL",
    "ms excel": "Excel",
    "microsoft excel": "Excel",
    "restful api": "REST API",
    "rest apis": "REST API",
    "restful apis": "REST API",
    "natural language processing": "NLP",
    "fitz": "PyMuPDF",
    "gcp": "Google Cloud",
    "shell": "Shell Scripting",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "problem-solving": "Problem Solving",
    "team work": "Teamwork",
    "team player": "Teamwork",
    "time-management": "Time Management",
    "critical-thinking": "Critical Thinking",
}

# Build reverse lookup: canonical skill -> category
SKILL_TO_CATEGORY = {}
for category_name, skills in SKILL_CATEGORIES.items():
    for skill in skills:
        SKILL_TO_CATEGORY[skill.lower()] = (skill, category_name)


def _term_present(text_lower, term_lower):
    """
    Match a skill keyword cleanly on token boundaries so short names like
    'C' or 'R' do not match substrings inside unrelated English words.
    """
    if term_lower == "c":
        return bool(re.search(r"(?<![a-z0-9_+#])c(?![a-z0-9_+#])", text_lower))
    if term_lower == "r":
        return bool(re.search(r"(?<![a-z0-9_])r(?![a-z0-9_])", text_lower))
    escaped = re.escape(term_lower)
    pattern = rf"(?<![a-z0-9_]){escaped}(?![a-z0-9_])"
    return bool(re.search(pattern, text_lower))


def extract_skills_from_text(text):
    """
    Scan text and return:
    - categorized: OrderedDict[category -> list[skill_name]]
    - flat: list of dicts [{'skill_name': ..., 'category': ...}]
    """
    categorized = OrderedDict((cat, []) for cat in SKILL_CATEGORIES.keys())
    if not text:
        return {"categorized": categorized, "flat": []}

    text_lower = text.lower()
    found_canonical = set()

    # 1. Check canonical skills
    for category_name, skills in SKILL_CATEGORIES.items():
        for skill in skills:
            if _term_present(text_lower, skill.lower()):
                found_canonical.add(skill)

    # 2. Check aliases and map them to canonical names
    for alias, canonical in SKILL_ALIASES.items():
        if canonical not in found_canonical and _term_present(text_lower, alias):
            found_canonical.add(canonical)

    # 3. Populate ordered categorized result
    flat = []
    for category_name, skills in SKILL_CATEGORIES.items():
        for skill in skills:
            if skill in found_canonical:
                categorized[category_name].append(skill)
                flat.append({"skill_name": skill, "category": category_name})

    return {"categorized": categorized, "flat": flat}


def categorize_skill(skill_name):
    """Return canonical category for a skill name, defaulting to 'Databases & Tools'."""
    cleaned = (skill_name or "").strip()
    if not cleaned:
        return "Databases & Tools"
    low = cleaned.lower()
    if low in SKILL_TO_CATEGORY:
        return SKILL_TO_CATEGORY[low][1]
    if low in SKILL_ALIASES:
        canonical = SKILL_ALIASES[low]
        return SKILL_TO_CATEGORY[canonical.lower()][1]
    return "Databases & Tools"
