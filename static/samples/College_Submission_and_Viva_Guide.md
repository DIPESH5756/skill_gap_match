# SkillMatchAI College Submission and Viva Guide

## Project summary

SkillMatchAI is a Flask and SQLite demonstration platform for resume skill extraction, certificate text checks, job matching, skill-gap summaries, and a group selection-rate audit. Its matching score combines TF-IDF cosine similarity (55%) with required-skill overlap (45%). It is a college prototype, not a production hiring system.

## What to show in a demo

1. Start the project from the project folder with `venv\Scripts\python.exe -m flask --app app run`.
2. Open the local address printed by Flask. The login page lists the demo recruiter sign-in. Aarav Sharma and Priya Nair are the original seeded candidates. Five more fictional candidates are included for a three-strong-fit and two-weak-fit comparison against the example `ai engineer` role. Demo candidate accounts use the password `Candidate@123`.
3. In the recruiter workspace, select a job role. Search and filter candidates, select up to three candidates to compare role-match scores, and review matched skills, missing skills, and certificate text reports.
4. Open **Fairness & Bias Audit**. Choose one job or all recorded roles, explain the group table, the selection-rate chart, the DI ratio, and the limits shown below the chart.
5. If demonstrating the candidate workflow, create a candidate account, upload the included sample PDF or DOCX resume, review extracted skills, and run the job matching page. Avoid uploading private personal documents to a public demo.

## Five-candidate comparison example

The `static/samples/candidates` folder contains PDF and DOCX versions of five fictional resumes. Select the existing `ai engineer` role in the recruiter dashboard to see the intended split: Meera Iyer, Arjun Patel, and Nisha Kapoor include the role's listed skills; Kavya Sen and Kabir Thomas are deliberately unrelated profiles. Scores are calculated by the project's normal matching logic and can vary if the role description or requirements change.

## Submission checklist

- Include the source folders `modules`, `database`, `templates`, and `static`, plus `app.py` and `requirements.txt`.
- Include the sample resume in both PDF and DOCX formats and this guide.
- In the report, describe the flow as resume parsing, skill review, evidence text checking, explainable job matching, skill-gap review, and group-level fairness review.
- State that seeded demo candidates, fairness records, and scores are illustrative. Do not present them as measured research results or real hiring outcomes.
- Run the app from a clean copy before the presentation and confirm the required packages are available.

## Viva questions and short answers

**1. What problem does SkillMatchAI address?**

It organizes resume skills against job requirements and shows supporting evidence and gaps so a reviewer can inspect the result.

**2. How are PDF and DOCX resumes handled?**

The document parser extracts text with PyMuPDF for PDF files and python-docx for DOCX files. A skills dictionary then identifies recognized skills in the text.

**3. What is TF-IDF?**

Term Frequency–Inverse Document Frequency weights words by how often they appear in one document and how uncommon they are across the compared documents. It helps compare resume and job-description text.

**4. What does cosine similarity mean here?**

It measures how closely the two TF-IDF vectors point in the same direction. A higher value means more overlap in weighted terms, not proof that someone will perform well.

**5. How is the final match score formed?**

The prototype uses 55% TF-IDF cosine similarity and 45% required-skill overlap. The page also lists matched and missing skills so the combined score can be inspected.

**6. What does certificate verification prove?**

Only that extracted certificate text contains words that support listed skills. The prototype does not confirm issuer identity, certificate authenticity, or that a candidate personally completed the work.

**7. What is the Disparate Impact Ratio?**

For each group, the audit divides its selection rate by the highest selection rate among the groups in the selected scope. A value below 0.80 is shown as a review signal under the four-fifths screening rule.

**8. Does a ratio below 0.80 prove discrimination?**

No. It is a screening signal, not a causal test, legal finding, or proof of discrimination. Sample size, group definitions, missing context, and other factors matter.

**9. Why can Pandas be replaced by a Python fallback?**

The module tries Pandas aggregation first and falls back to standard Python aggregation if Pandas cannot load. That keeps the summary available in constrained environments.

**10. What are the main limitations?**

The demo uses synthetic fairness rows, a small skill vocabulary, keyword-based extraction, and text-only evidence checks. TF-IDF is not a validated hiring model. Human reviewers must inspect context, and the audit cannot guarantee fair outcomes.

**11. What would you improve next?**

Use consented and representative data, validate skill extraction and match quality, add privacy and access controls, evaluate outcomes with qualified reviewers, and document data retention and audit procedures before any real-world use.

## Suggested closing statement

“SkillMatchAI is a transparent academic prototype. It demonstrates resume parsing, explainable text matching, evidence text checks, and a group selection-rate audit. Its scores and fairness flags support review; they do not make or justify a hiring decision.”
