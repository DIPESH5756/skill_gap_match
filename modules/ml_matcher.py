"""
SkillMatchAI Machine Learning Job Matcher
Uses Scikit-learn TfidfVectorizer and cosine_similarity to compute real,
explainable job matching scores between candidate resumes and job descriptions.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from modules.skill_extractor import extract_skills_from_text


def _normalize_skill_list(skills):
    """Deduplicate skill names preserving original casing."""
    seen = set()
    cleaned = []
    for s in skills or []:
        val = (s or "").strip()
        if val and val.lower() not in seen:
            seen.add(val.lower())
            cleaned.append(val)
    return cleaned


def compute_job_match(resume_text, candidate_skills, job_title, job_description, job_required_skills=None):
    """
    Calculate a real ML job match report using Scikit-learn TF-IDF + Cosine Similarity
    combined with explicit skill-requirement overlap.
    """
    cand_skills_clean = _normalize_skill_list(candidate_skills)
    cand_skills_lower = {s.lower() for s in cand_skills_clean}

    # Combine candidate resume text and confirmed skills into candidate document
    candidate_doc = f"{resume_text or ''} {' '.join(cand_skills_clean)}".strip()
    job_skills_from_text = [
        item["skill_name"] for item in extract_skills_from_text(f"{job_title} {job_description}")["flat"]
    ]
    required_skills = _normalize_skill_list((job_required_skills or []) + job_skills_from_text)

    job_doc = f"{job_title or ''} {job_description or ''} {' '.join(required_skills)}".strip()

    if not candidate_doc or not job_doc:
        return {
            "match_score": 0.0,
            "tfidf_score": 0.0,
            "skill_overlap_score": 0.0,
            "matched_skills": [],
            "missing_skills": required_skills,
            "top_keywords": [],
        }

    # 1. Scikit-learn TF-IDF + Cosine Similarity
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([candidate_doc, job_doc])
        cos_sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
        tfidf_score = round(max(0.0, min(100.0, cos_sim * 100.0)), 1)

        # Extract top overlapping TF-IDF features for transparency
        feature_names = vectorizer.get_feature_names_out()
        cand_vec = tfidf_matrix[0].toarray()[0]
        job_vec = tfidf_matrix[1].toarray()[0]
        overlap_weights = []
        for idx, term in enumerate(feature_names):
            if cand_vec[idx] > 0 and job_vec[idx] > 0:
                overlap_weights.append((term, float(cand_vec[idx] * job_vec[idx])))
        overlap_weights.sort(key=lambda x: x[1], reverse=True)
        top_keywords = [term for term, _ in overlap_weights[:8]]
    except ValueError:
        tfidf_score = 0.0
        top_keywords = []

    # 2. Skill Overlap Score
    # Also check if required skill appears directly in resume text even if not in skills table
    resume_lower = (resume_text or "").lower()
    matched_skills = []
    missing_skills = []
    for req in required_skills:
        if req.lower() in cand_skills_lower or req.lower() in resume_lower:
            matched_skills.append(req)
        else:
            missing_skills.append(req)

    if required_skills:
        skill_overlap_score = round((len(matched_skills) / len(required_skills)) * 100.0, 1)
    else:
        skill_overlap_score = tfidf_score

    # 3. Combined Explainable Match Score (55% TF-IDF Cosine + 45% Required Skill Overlap)
    overall_score = round(0.55 * tfidf_score + 0.45 * skill_overlap_score, 1)

    return {
        "match_score": overall_score,
        "tfidf_score": tfidf_score,
        "skill_overlap_score": skill_overlap_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "top_keywords": top_keywords,
    }
