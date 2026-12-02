from typing import Any, Dict, Optional

from app.services.ats_engine import ATSEngine
from app.services.nlp_engine import NLPEngine
from app.services.resume_parser import ResumeParser
from app.services.resume_quality_pipeline import resume_quality_pipeline


class EvaluationEngine:
    """
    Unified AI Evaluation Engine for HireMind AI.
    Single source of truth for strict Corporate ATS Scoring, Skill Gap Analysis,
    Forensic Red Flags, and Job Description Alignment.
    """

    def evaluate_resume(
        self,
        raw_text: str,
        parsed_sections: Optional[Dict[str, Any]] = None,
        job_description_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        sections = parsed_sections or ResumeParser.identify_sections(raw_text or "")

        # 1. Multi-Industry Skill Extraction
        skills_found = NLPEngine.extract_skills(raw_text or "")

        # 2. Strict Quality + Corporate ATS Evaluation
        quality_analysis = resume_quality_pipeline.analyze(raw_text or "", sections)
        ats_eval = ATSEngine.evaluate(raw_text or "", sections, skills_found)

        # 3. Job Description Match (Dynamic NLP skill extraction from JD, never hardcoded!)
        job_match = None
        if job_description_text:
            jd_skills = set(NLPEngine.extract_skills(job_description_text))
            resume_skill_set = set(skills_found)
            matched_skills = sorted(list(resume_skill_set.intersection(jd_skills)))
            missing_skills = sorted(list(jd_skills.difference(resume_skill_set)))

            if jd_skills:
                match_score = round((len(matched_skills) / len(jd_skills)) * 100.0, 1)
            else:
                match_score = round(min(85.0, max(15.0, ats_eval["ats_score"] * 0.85)), 1)

            job_match = {
                "match_score": match_score,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
            }

        industry_info = ats_eval["industry_classification"]
        missing_domain_skills = (
            job_match["missing_skills"] if job_match else industry_info.get("missing_domain_skills", [])
        )

        return {
            "ats_score": ats_eval["ats_score"],
            "rating": ats_eval["rating"],
            "quality_breakdown": quality_analysis,
            "section_scores": ats_eval["section_scores"],
            "explainable_breakdown": ats_eval["explainable_breakdown"],
            "audit_checks": ats_eval["audit_checks"],
            "red_flags": ats_eval["red_flags"],
            "skills_found": skills_found,
            "missing_skills": missing_domain_skills,
            "strengths": ats_eval["strengths"],
            "recommendations": ats_eval["suggestions"],
            "industry_classification": industry_info,
            "career_suggestions": industry_info.get("recommended_roles", []),
            "job_match": job_match,
            "word_count": ats_eval["word_count"],
            "metrics_count": ats_eval["metrics_count"],
        }


evaluation_engine = EvaluationEngine()
