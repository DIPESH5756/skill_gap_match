"""
SkillMatchAI Evidence Verification Module
Extracts certificate text, checks claimed candidate skills against certificate
content, and calculates transparent confidence indicators.

IMPORTANT LIMITATION:
Document-text checks only verify whether uploaded certificates mention claimed
skills. They do NOT establish cryptographic or official issuer authenticity
without direct verification from the issuing organization.
"""

from modules.skill_extractor import _term_present, extract_skills_from_text

CERT_CONTEXT_KEYWORDS = [
    "certificate", "certified", "completion", "completed", "successfully",
    "awarded", "course", "training", "bootcamp", "workshop", "internship",
    "credential", "issued", "verify", "grade", "specialization",
]

LIMITATION_DISCLAIMER = (
    "Document-text checks verify whether uploaded certificates mention claimed skills, "
    "but they do not establish genuine certificate authenticity without direct verification "
    "from the issuing organization."
)


def verify_certificate_evidence(cert_text, claimed_skills, cert_title="", issuer=""):
    """
    Compare extracted certificate text against the candidate's claimed skills.
    Returns matched skills, certificate-detected skills, confidence score (0-100),
    confidence label, and explanation notes.
    """
    combined_text = f"{cert_title} {issuer} {cert_text}".strip()
    combined_lower = combined_text.lower()

    # Skills detected anywhere inside the certificate text
    cert_detected = extract_skills_from_text(combined_text)["flat"]
    cert_detected_names = [item["skill_name"] for item in cert_detected]

    # Compare against candidate's claimed skills
    matched_claimed = []
    seen = set()
    for skill in claimed_skills:
        skill_clean = (skill or "").strip()
        if not skill_clean or skill_clean.lower() in seen:
            continue
        if _term_present(combined_lower, skill_clean.lower()):
            matched_claimed.append(skill_clean)
            seen.add(skill_clean.lower())

    # Check certificate structure cues (e.g., words like 'certificate', 'completed')
    context_hits = sum(1 for kw in CERT_CONTEXT_KEYWORDS if kw in combined_lower)
    context_bonus = min(context_hits * 5, 25)

    if matched_claimed:
        # Base 50 pts for matching at least 1 claimed skill + up to 25 pts for multiple matches + up to 25 pts for cert cues
        skill_breadth_bonus = min(len(matched_claimed) * 10, 25)
        confidence_score = min(100.0, round(50.0 + skill_breadth_bonus + context_bonus, 1))
    elif cert_detected_names:
        confidence_score = min(45.0, round(20.0 + context_bonus, 1))
    else:
        confidence_score = min(20.0, float(context_bonus))

    if confidence_score >= 70:
        confidence_label = "High Text Support"
    elif confidence_score >= 40:
        confidence_label = "Moderate Text Support"
    elif confidence_score > 0:
        confidence_label = "Low / Partial Support"
    else:
        confidence_label = "No Skill Match Found"

    return {
        "matched_skills": matched_claimed,
        "cert_detected_skills": cert_detected_names,
        "confidence_score": confidence_score,
        "confidence_label": confidence_label,
        "context_hits": context_hits,
        "disclaimer": LIMITATION_DISCLAIMER,
    }
