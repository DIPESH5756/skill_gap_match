"""
SkillMatchAI Skill Gap & Learning Roadmap Module
Identifies missing role skills, recommends practical learning resources,
and builds a phased upskilling roadmap with readiness indicators.
"""

LEARNING_RESOURCES = {
    "Python": {
        "resource": "Python.org Official Tutorial & Real Python",
        "url": "https://docs.python.org/3/tutorial/",
        "phase": "Phase 1: Core Foundations",
        "hours": 14,
        "focus": "Data structures, functions, file handling, and OOP",
    },
    "Flask": {
        "resource": "Flask Mega-Tutorial & Pallets Documentation",
        "url": "https://flask.palletsprojects.com/",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 10,
        "focus": "Routing, Jinja2 templates, forms, and SQLite integration",
    },
    "SQL": {
        "resource": "SQLBolt Interactive Lessons",
        "url": "https://sqlbolt.com/",
        "phase": "Phase 1: Core Foundations",
        "hours": 8,
        "focus": "SELECT queries, JOINs, aggregations, and schema design",
    },
    "SQLite": {
        "resource": "Python sqlite3 Official Guide",
        "url": "https://docs.python.org/3/library/sqlite3.html",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 5,
        "focus": "Parameterized queries, foreign keys, and transactions",
    },
    "Git": {
        "resource": "Pro Git Book & GitHub Skills",
        "url": "https://skills.github.com/",
        "phase": "Phase 1: Core Foundations",
        "hours": 4,
        "focus": "Commits, branching, pull requests, and merge resolution",
    },
    "HTML": {
        "resource": "MDN Web Docs — Structuring the Web",
        "url": "https://developer.mozilla.org/en-US/docs/Learn/HTML",
        "phase": "Phase 1: Core Foundations",
        "hours": 6,
        "focus": "Semantic HTML5, accessible forms, and tables",
    },
    "CSS": {
        "resource": "MDN Web Docs — CSS Layout (Flexbox & Grid)",
        "url": "https://developer.mozilla.org/en-US/docs/Learn/CSS",
        "phase": "Phase 1: Core Foundations",
        "hours": 8,
        "focus": "Responsive Flexbox, CSS Grid, and modern UI styling",
    },
    "JavaScript": {
        "resource": "JavaScript.info Modern JS Tutorial",
        "url": "https://javascript.info/",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 12,
        "focus": "DOM manipulation, Fetch API, and async programming",
    },
    "Bootstrap": {
        "resource": "Bootstrap 5 Official Documentation",
        "url": "https://getbootstrap.com/docs/5.3/getting-started/introduction/",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 4,
        "focus": "Grid system, responsive cards, and components",
    },
    "Scikit-learn": {
        "resource": "Scikit-learn User Guide (Feature Extraction & Metrics)",
        "url": "https://scikit-learn.org/stable/user_guide.html",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 12,
        "focus": "TfidfVectorizer, Cosine Similarity, and model evaluation",
    },
    "Pandas": {
        "resource": "Kaggle Learn — Pandas Course",
        "url": "https://www.kaggle.com/learn/pandas",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 8,
        "focus": "DataFrames, groupby aggregations, and data cleaning",
    },
    "NumPy": {
        "resource": "NumPy Quickstart Tutorial",
        "url": "https://numpy.org/doc/stable/user/quickstart.html",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 6,
        "focus": "Vectorized arrays and linear algebra operations",
    },
    "Matplotlib": {
        "resource": "Matplotlib Official Tutorials",
        "url": "https://matplotlib.org/stable/tutorials/index.html",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 5,
        "focus": "Bar charts, comparison plots, and dashboard exports",
    },
    "NLP": {
        "resource": "Scikit-learn Working With Text Data",
        "url": "https://scikit-learn.org/stable/tutorial/text_analytics/working_with_text_data.html",
        "phase": "Phase 2: Applied Frameworks & Data",
        "hours": 8,
        "focus": "Tokenization, TF-IDF weighting, and text similarity",
    },
    "REST API": {
        "resource": "MDN HTTP & REST API Design Guide",
        "url": "https://developer.mozilla.org/en-US/docs/Web/HTTP",
        "phase": "Phase 3: Deployment, Testing & Collaboration",
        "hours": 6,
        "focus": "HTTP methods, JSON endpoints, and status codes",
    },
    "Docker": {
        "resource": "Docker Getting Started Curriculum",
        "url": "https://docs.docker.com/get-started/",
        "phase": "Phase 3: Deployment, Testing & Collaboration",
        "hours": 6,
        "focus": "Dockerfiles, containers, and reproducible environments",
    },
    "Unit Testing": {
        "resource": "Pytest & Python unittest Guide",
        "url": "https://docs.pytest.org/en/stable/getting-started.html",
        "phase": "Phase 3: Deployment, Testing & Collaboration",
        "hours": 5,
        "focus": "Assertions, fixtures, and automated regression checks",
    },
    "Communication": {
        "resource": "Technical Writing & STAR Interview Practice",
        "url": "https://developers.google.com/tech-writing",
        "phase": "Phase 3: Deployment, Testing & Collaboration",
        "hours": 4,
        "focus": "Clear documentation, project demos, and structured answers",
    },
    "Problem Solving": {
        "resource": "NeetCode / LeetCode Beginner Practice",
        "url": "https://neetcode.io/roadmap",
        "phase": "Phase 1: Core Foundations",
        "hours": 10,
        "focus": "Arrays, hashing, string manipulation, and debugging",
    },
    "Teamwork": {
        "resource": "GitHub Collaborative Workflow Guide",
        "url": "https://docs.github.com/en/get-started/quickstart/github-flow",
        "phase": "Phase 3: Deployment, Testing & Collaboration",
        "hours": 3,
        "focus": "Code reviews, issue tracking, and shared branches",
    },
}


def build_skill_gap_roadmap(matched_skills, missing_skills):
    """
    Build a structured skill-gap report with readiness percentage,
    curated learning recommendations, and a 3-phase learning roadmap.
    """
    total_req = len(matched_skills) + len(missing_skills)
    readiness_pct = round((len(matched_skills) / total_req) * 100.0, 1) if total_req > 0 else 0.0

    recommendations = []
    phases = {
        "Phase 1: Core Foundations": [],
        "Phase 2: Applied Frameworks & Data": [],
        "Phase 3: Deployment, Testing & Collaboration": [],
    }

    total_hours = 0
    for skill in missing_skills:
        info = LEARNING_RESOURCES.get(
            skill,
            {
                "resource": f"Official Documentation & Hands-on Mini Project for {skill}",
                "url": f"https://www.google.com/search?q={skill.replace(' ', '+')}+tutorial+documentation",
                "phase": "Phase 2: Applied Frameworks & Data",
                "hours": 6,
                "focus": f"Core concepts, syntax, and one portfolio example using {skill}",
            },
        )
        entry = {
            "skill": skill,
            "resource": info["resource"],
            "url": info["url"],
            "phase": info["phase"],
            "hours": info["hours"],
            "focus": info["focus"],
        }
        recommendations.append(entry)
        phases[info["phase"]].append(entry)
        total_hours += info["hours"]

    return {
        "readiness_pct": readiness_pct,
        "matched_count": len(matched_skills),
        "missing_count": len(missing_skills),
        "total_required": total_req,
        "estimated_hours": total_hours,
        "recommendations": recommendations,
        "phases": phases,
    }
