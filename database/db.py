"""
SkillMatchAI Database Module (SQLite)
Handles connection management, schema initialization, legacy table migration,
and initial demonstration data seeding.
"""

import json
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash
from modules.demo_candidate_data import DEMO_CANDIDATES

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "skillmatchai.db"


def get_db_connection():
    """Return a SQLite connection with Row dictionary access and foreign keys enabled."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all SkillMatchAI tables and migrate any existing legacy candidate accounts."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Unified Users table (Candidates and Recruiters)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('candidate', 'recruiter')) DEFAULT 'candidate',
        company_name TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 2. Candidate Profile Details
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidate_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        headline TEXT DEFAULT 'Computer Science & Engineering Student',
        education TEXT DEFAULT '',
        experience_years REAL DEFAULT 0,
        location TEXT DEFAULT '',
        target_role TEXT DEFAULT 'Software Engineer / Python Developer',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    # 3. Uploaded Resumes Metadata & Extracted Text
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        stored_path TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        extracted_text TEXT NOT NULL,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    # 4. Extracted Skills (Categorized & Reviewable)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS extracted_skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        resume_id INTEGER,
        skill_name TEXT NOT NULL,
        category TEXT NOT NULL,
        is_confirmed INTEGER DEFAULT 1,
        has_evidence INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE SET NULL
    )
    """)

    # 5. Uploaded Certificates & Evidence Checks
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS certificates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        issuer TEXT DEFAULT '',
        filename TEXT NOT NULL,
        stored_path TEXT NOT NULL,
        extracted_text TEXT NOT NULL,
        matched_skills TEXT DEFAULT '[]',
        confidence_score REAL DEFAULT 0,
        confidence_label TEXT DEFAULT 'Unverified',
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    # 6. Job Descriptions Posted by Recruiters
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_descriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recruiter_id INTEGER,
        title TEXT NOT NULL,
        company TEXT NOT NULL,
        location TEXT DEFAULT 'Remote / Hybrid',
        description_text TEXT NOT NULL,
        required_skills TEXT DEFAULT '[]',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (recruiter_id) REFERENCES users(id) ON DELETE SET NULL
    )
    """)

    # 7. Machine Learning Matching Results
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS matching_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        job_id INTEGER NOT NULL,
        match_score REAL NOT NULL,
        tfidf_score REAL DEFAULT 0,
        skill_overlap_score REAL DEFAULT 0,
        matched_skills TEXT DEFAULT '[]',
        missing_skills TEXT DEFAULT '[]',
        calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (candidate_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (job_id) REFERENCES job_descriptions(id) ON DELETE CASCADE
    )
    """)

    # 8. Fairness & Bias Audit Records
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fairness_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER,
        candidate_group TEXT NOT NULL,
        selected INTEGER NOT NULL CHECK(selected IN (0, 1)),
        match_score REAL NOT NULL,
        is_synthetic INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (job_id) REFERENCES job_descriptions(id) ON DELETE SET NULL
    )
    """)

    # 9. Contact Inquiries
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contact_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        subject TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Migrate legacy rows from the original `candidates` table if it exists
    legacy_table = cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='candidates'"
    ).fetchone()
    if legacy_table:
        legacy_rows = cursor.execute("SELECT name, email, password FROM candidates").fetchall()
        for row in legacy_rows:
            cursor.execute(
                """
                INSERT OR IGNORE INTO users (name, email, password, role)
                VALUES (?, ?, ?, 'candidate')
                """,
                (row["name"].strip(), row["email"].strip().lower(), row["password"])
            )

    # Ensure every candidate user has a profile row
    candidate_users = cursor.execute(
        "SELECT id FROM users WHERE role = 'candidate'"
    ).fetchall()
    for user in candidate_users:
        cursor.execute(
            "INSERT OR IGNORE INTO candidate_profiles (user_id) VALUES (?)",
            (user["id"],)
        )

    # Seed realistic demonstration job descriptions if none exist yet
    job_count = cursor.execute("SELECT COUNT(*) FROM job_descriptions").fetchone()[0]
    if job_count == 0:
        demo_recruiter = cursor.execute(
            "SELECT id FROM users WHERE email = 'recruiter@skillmatchai.demo'"
        ).fetchone()
        if not demo_recruiter:
            cursor.execute(
                """
                INSERT INTO users (name, email, password, role, company_name)
                VALUES (?, ?, ?, 'recruiter', ?)
                """,
                (
                    "Alex Morgan",
                    "recruiter@skillmatchai.demo",
                    generate_password_hash("Recruiter@123"),
                    "SkillMatch Labs",
                ),
            )
            recruiter_id = cursor.lastrowid
        else:
            recruiter_id = demo_recruiter["id"]

        sample_jobs = [
            (
                recruiter_id,
                "Junior Python & Flask Backend Developer",
                "SkillMatch Labs",
                "Bengaluru / Remote",
                (
                    "We are hiring a Junior Python & Flask Backend Developer to build REST APIs, "
                    "integrate SQLite/PostgreSQL databases, write clean modular Python code, "
                    "use Git for version control, and collaborate across engineering teams. "
                    "Experience with HTML, CSS, JavaScript, Scikit-learn, or Docker is a strong plus."
                ),
                json.dumps(["Python", "Flask", "SQL", "SQLite", "Git", "HTML", "CSS", "REST API", "Problem Solving"]),
            ),
            (
                recruiter_id,
                "Associate AI / Machine Learning Engineer",
                "NovaData Systems",
                "Hyderabad / Hybrid",
                (
                    "Looking for an Associate ML Engineer skilled in Python, Scikit-learn, Pandas, "
                    "NumPy, Matplotlib, TF-IDF NLP pipelines, data preprocessing, and SQL. "
                    "Familiarity with Flask deployment, Jupyter Notebook, and Statistics is desired."
                ),
                json.dumps(["Python", "Scikit-learn", "Pandas", "NumPy", "Matplotlib", "NLP", "SQL", "Git", "Communication"]),
            ),
            (
                recruiter_id,
                "Full-Stack Web Developer (Intern / Entry-Level)",
                "FinPulse Analytics",
                "Pune / Remote",
                (
                    "Join our web engineering team to craft responsive dashboards using HTML5, CSS3, "
                    "JavaScript, Bootstrap, Python, Flask, and SQL databases. Strong teamwork, "
                    "debugging, and GitHub workflow skills required."
                ),
                json.dumps(["HTML", "CSS", "JavaScript", "Bootstrap", "Python", "Flask", "SQL", "Git", "Teamwork"]),
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO job_descriptions (recruiter_id, title, company, location, description_text, required_skills)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            sample_jobs,
        )

    # Seed synthetic fairness demonstration data if empty
    fairness_count = cursor.execute("SELECT COUNT(*) FROM fairness_records").fetchone()[0]
    if fairness_count == 0:
        first_job = cursor.execute("SELECT id FROM job_descriptions ORDER BY id ASC LIMIT 1").fetchone()
        job_id = first_job["id"] if first_job else None
        synthetic_rows = [
            # Group A (e.g., Campus Cohort A): 8/12 selected = 66.7%
            (job_id, "Group A (Tier-1 Metro)", 1, 88.5, 1),
            (job_id, "Group A (Tier-1 Metro)", 1, 84.2, 1),
            (job_id, "Group A (Tier-1 Metro)", 1, 81.0, 1),
            (job_id, "Group A (Tier-1 Metro)", 1, 79.4, 1),
            (job_id, "Group A (Tier-1 Metro)", 1, 77.1, 1),
            (job_id, "Group A (Tier-1 Metro)", 1, 75.0, 1),
            (job_id, "Group A (Tier-1 Metro)", 1, 72.3, 1),
            (job_id, "Group A (Tier-1 Metro)", 1, 70.8, 1),
            (job_id, "Group A (Tier-1 Metro)", 0, 62.4, 1),
            (job_id, "Group A (Tier-1 Metro)", 0, 58.9, 1),
            (job_id, "Group A (Tier-1 Metro)", 0, 54.0, 1),
            (job_id, "Group A (Tier-1 Metro)", 0, 49.5, 1),
            # Group B (e.g., Campus Cohort B): 7/12 selected = 58.3% (DI ratio = 0.875 >= 0.80)
            (job_id, "Group B (Tier-2/3 Regional)", 1, 86.1, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 1, 82.7, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 1, 78.6, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 1, 76.2, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 1, 74.5, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 1, 71.9, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 1, 69.8, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 0, 65.1, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 0, 61.3, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 0, 57.2, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 0, 52.8, 1),
            (job_id, "Group B (Tier-2/3 Regional)", 0, 47.0, 1),
            # Group C (Non-Traditional / Career Switchers): 4/10 selected = 40.0% (DI ratio = 0.60 < 0.80 -> Flagged!)
            (job_id, "Group C (Non-Traditional)", 1, 85.0, 1),
            (job_id, "Group C (Non-Traditional)", 1, 80.3, 1),
            (job_id, "Group C (Non-Traditional)", 1, 76.9, 1),
            (job_id, "Group C (Non-Traditional)", 1, 73.4, 1),
            (job_id, "Group C (Non-Traditional)", 0, 71.2, 1),
            (job_id, "Group C (Non-Traditional)", 0, 68.5, 1),
            (job_id, "Group C (Non-Traditional)", 0, 63.0, 1),
            (job_id, "Group C (Non-Traditional)", 0, 59.1, 1),
            (job_id, "Group C (Non-Traditional)", 0, 55.4, 1),
            (job_id, "Group C (Non-Traditional)", 0, 50.2, 1),
        ]
        cursor.executemany(
            """
            INSERT INTO fairness_records (job_id, candidate_group, selected, match_score, is_synthetic)
            VALUES (?, ?, ?, ?, ?)
            """,
            synthetic_rows,
        )

    # Seed 2 realistic demo candidates with resumes, skills & evidence if not present
    demo_candidates = [
        {
            "name": "Aarav Sharma (Demo)",
            "email": "aarav.demo@skillmatchai.demo",
            "headline": "Python & Flask Backend Developer | B.Tech CSE",
            "education": "B.Tech Computer Science & Engineering",
            "target_role": "Junior Python & Flask Backend Developer",
            "location": "Bengaluru",
            "resume_text": (
                "Aarav Sharma - Python and Flask Backend Developer. "
                "Built REST API services using Python, Flask, SQLite, SQL, HTML, CSS, and Git. "
                "Collaborated in agile student teams with strong problem solving and communication skills."
            ),
            "skills": [
                ("Python", "Programming Languages", 1),
                ("SQL", "Programming Languages", 1),
                ("HTML", "Programming Languages", 0),
                ("CSS", "Programming Languages", 0),
                ("Flask", "Frameworks & Libraries", 1),
                ("SQLite", "Databases & Tools", 0),
                ("Git", "Databases & Tools", 0),
                ("REST API", "Databases & Tools", 0),
                ("Problem Solving", "Soft Skills", 0),
                ("Communication", "Soft Skills", 0),
            ],
            "cert_title": "Python & Flask Web Development Bootcamp",
            "cert_issuer": "NPTEL / Coursera Demo",
            "cert_matched": ["Python", "Flask", "SQL"],
            "cert_score": 90.0,
            "cert_label": "High Text Support",
        },
        {
            "name": "Priya Nair (Demo)",
            "email": "priya.demo@skillmatchai.demo",
            "headline": "AI/ML & Data Analytics Enthusiast | B.Tech CSE",
            "education": "B.Tech Computer Science (AI Specialization)",
            "target_role": "Associate AI / Machine Learning Engineer",
            "location": "Hyderabad",
            "resume_text": (
                "Priya Nair - Associate AI and Machine Learning Engineer. "
                "Experienced in Python, Scikit-learn, Pandas, NumPy, Matplotlib, NLP, SQL, and Git. "
                "Developed TF-IDF document similarity pipelines with strong analytical thinking and communication."
            ),
            "skills": [
                ("Python", "Programming Languages", 1),
                ("SQL", "Programming Languages", 0),
                ("Scikit-learn", "Frameworks & Libraries", 1),
                ("Pandas", "Frameworks & Libraries", 1),
                ("NumPy", "Frameworks & Libraries", 0),
                ("Matplotlib", "Frameworks & Libraries", 0),
                ("NLP", "Frameworks & Libraries", 0),
                ("Git", "Databases & Tools", 0),
                ("Communication", "Soft Skills", 0),
            ],
            "cert_title": "Applied Machine Learning with Scikit-learn",
            "cert_issuer": "SkillMatch Academy Demo",
            "cert_matched": ["Python", "Scikit-learn", "Pandas"],
            "cert_score": 88.0,
            "cert_label": "High Text Support",
        },
    ]

    for dc in demo_candidates:
        existing = cursor.execute(
            "SELECT id FROM users WHERE email = ?", (dc["email"],)
        ).fetchone()
        if not existing:
            cursor.execute(
                """
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, 'candidate')
                """,
                (dc["name"], dc["email"], generate_password_hash("Candidate@123")),
            )
            dc_uid = cursor.lastrowid
            cursor.execute(
                """
                INSERT INTO candidate_profiles (user_id, headline, education, target_role, location)
                VALUES (?, ?, ?, ?, ?)
                """,
                (dc_uid, dc["headline"], dc["education"], dc["target_role"], dc["location"]),
            )
            cursor.execute(
                """
                INSERT INTO resumes (user_id, filename, stored_path, file_type, file_size, extracted_text)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (dc_uid, "demo_resume.pdf", "sample_data/demo_seed", "PDF", 2048, dc["resume_text"]),
            )
            dc_rid = cursor.lastrowid
            for sk_name, sk_cat, has_ev in dc["skills"]:
                cursor.execute(
                    """
                    INSERT INTO extracted_skills (user_id, resume_id, skill_name, category, is_confirmed, has_evidence)
                    VALUES (?, ?, ?, ?, 1, ?)
                    """,
                    (dc_uid, dc_rid, sk_name, sk_cat, has_ev),
                )
            cursor.execute(
                """
                INSERT INTO certificates (
                    user_id, title, issuer, filename, stored_path, extracted_text,
                    matched_skills, confidence_score, confidence_label
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dc_uid,
                    dc["cert_title"],
                    dc["cert_issuer"],
                    "demo_certificate.pdf",
                    "sample_data/demo_seed",
                    f"Certificate of Completion awarded to {dc['name']} for {dc['cert_title']}.",
                    json.dumps(dc["cert_matched"]),
                    dc["cert_score"],
                    dc["cert_label"],
                ),
            )

    # Seed five fictional resumes that demonstrate three strong and two weak
    # matches against the example AI Engineer posting when it is selected.
    for dc in DEMO_CANDIDATES:
        existing = cursor.execute(
            "SELECT id FROM users WHERE email = ?", (dc["email"],)
        ).fetchone()
        if existing:
            continue

        cursor.execute(
            """INSERT INTO users (name, email, password, role)
               VALUES (?, ?, ?, 'candidate')""",
            (dc["name"], dc["email"], generate_password_hash("Candidate@123")),
        )
        user_id = cursor.lastrowid
        cursor.execute(
            """INSERT INTO candidate_profiles (user_id, headline, education, target_role, location)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, dc["headline"], dc["education"], dc["target_role"], dc["location"]),
        )
        resume_path = BASE_DIR / "static" / "samples" / "candidates" / f"{dc['resume_filename']}.pdf"
        resume_size = resume_path.stat().st_size if resume_path.exists() else 0
        cursor.execute(
            """INSERT INTO resumes (user_id, filename, stored_path, file_type, file_size, extracted_text)
               VALUES (?, ?, ?, 'PDF', ?, ?)""",
            (user_id, resume_path.name, str(resume_path), resume_size, dc["resume_text"]),
        )
        resume_id = cursor.lastrowid
        for skill_name, category in dc["skills"]:
            cursor.execute(
                """INSERT INTO extracted_skills (user_id, resume_id, skill_name, category, is_confirmed)
                   VALUES (?, ?, ?, ?, 1)""",
                (user_id, resume_id, skill_name, category),
            )

    conn.commit()
    conn.close()
