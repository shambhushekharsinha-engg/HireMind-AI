import re
from typing import Any, Dict, List

from app.services.kaggle_dataset_engine import KaggleDatasetEngine
from app.services.resume_quality_pipeline import resume_quality_pipeline


class ATSEngine:
    @classmethod
    def evaluate(cls, raw_text: str, sections: Dict[str, str], skills: List[str]) -> Dict[str, Any]:
        text_lower = (raw_text or "").lower()
        words = (raw_text or "").split()
        word_count = len(words)

        # Industry Domain Taxonomy across 14+ tech & non-tech sectors
        industry_info = KaggleDatasetEngine.detect_industry_field(skills, raw_text or "")

        # Run strict forensic quality analysis
        quality_res = resume_quality_pipeline.analyze(raw_text or "", sections)
        found_verbs = quality_res["action_verbs_detected"]
        metrics_count = quality_res["metrics_detected_count"]
        red_flags = list(quality_res.get("red_flags", []))

        # 1. Domain Skill Density Score (Max 30.0) — Strictly requires 12+ verified skills for full 30 pts
        skill_score = min(30.0, len(skills) * 2.5)
        if len(skills) < 5:
            red_flags.append(
                f"Low keyword density ({len(skills)} verified skills). Corporate ATS filters expect 10+ domain keywords."
            )

        # 2. Section Completeness & Chronological Timeline Hygiene (Max 22.0)
        section_weights = {
            "summary": 3.0,
            "skills": 4.0,
            "experience": 7.0,
            "education": 4.0,
            "projects": 4.0,
        }
        section_scores = {}
        total_section_points = 0.0
        for sec_name, weight in section_weights.items():
            content = sections.get(sec_name, "")
            if content and len(content.strip()) > 20:
                section_scores[sec_name] = weight
                total_section_points += weight
            else:
                section_scores[sec_name] = 0.0

        # Timeline Date Verification (Checks employment/education date ranges e.g. 2021 - 2024 or Jan 2023 - Present)
        has_timeline_dates = bool(re.search(r"\b(19|20)\d{2}\s*[-–to]+\s*((19|20)\d{2}|present|current)\b", text_lower))
        if not has_timeline_dates and word_count > 30:
            red_flags.append("Missing clear employment/education date ranges (e.g., '2022 - Present').")

        # 3. Length & Structural Formatting Score (Max 15.0)
        if 380 <= word_count <= 900:
            length_score = 15.0
        elif 220 <= word_count < 380:
            length_score = 9.0 + ((word_count - 220) / 160.0) * 6.0
        elif word_count < 220:
            length_score = max(4.0, (word_count / 220.0) * 10.0)
        else:
            deviation = word_count - 900
            length_score = max(4.0, 15.0 - (deviation * 0.015))

        # 4. Action Verbs & True Quantified Impact Score (Max 20.0)
        # Exclude passive phrases penalty + demand real impact metrics
        weak_penalty = len(quality_res.get("weak_phrases_detected", [])) * 3.0
        verb_pts = min(9.0, len(found_verbs) * 1.35)
        metric_pts = min(11.0, metrics_count * 2.5)
        impact_score = max(0.0, verb_pts + metric_pts - weak_penalty)

        # 5. Contact & Verifiable Profile Hygiene (Max 13.0)
        contact_score = 0.0
        has_email = bool(re.search(r"[\w\.-]+@[\w\.-]+\.\w+", raw_text or ""))
        has_phone = bool(re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", raw_text or ""))
        has_profile_link = bool(
            re.search(r"(linkedin\.com|github\.com|portfolio|behance\.net|dribbble\.com)", text_lower)
        )
        if has_email:
            contact_score += 5.0
        else:
            red_flags.append("Missing professional email address in header.")
        if has_phone:
            contact_score += 4.0
        else:
            red_flags.append("Missing phone number for recruiter callback.")
        if has_profile_link:
            contact_score += 4.0
        else:
            red_flags.append("No LinkedIn, GitHub, or Portfolio link detected.")

        # 6. Deductions for Pronouns & Generic Fluff
        hygiene_deductions = (quality_res.get("pronoun_count", 0) * 2.0) + (
            len(quality_res.get("fluff_buzzwords_detected", [])) * 2.0
        )
        if not has_timeline_dates and word_count > 30:
            hygiene_deductions += 4.0

        # Final Calibrated ATS Score (Only top-tier resumes exceed 85)
        raw_total = (
            skill_score + total_section_points + length_score + impact_score + contact_score - hygiene_deductions
        )
        total_score = round(min(98.0, max(5.0 if word_count > 0 else 0.0, raw_total)), 1)

        # Strict Corporate Percentile Rating
        if total_score >= 86:
            rating = "Top 5% (Enterprise ATS Ready)"
        elif total_score >= 74:
            rating = "Competitive (Minor Optimization Needed)"
        elif total_score >= 55:
            rating = "Average (Risk of Auto-Rejection)"
        else:
            rating = "High Rejection Risk (Major Revision Needed)"

        # Forensic 8-Point Audit Checklist
        audit_checks = [
            {"check": "Valid Email Address", "passed": has_email, "weight": "Critical"},
            {"check": "Phone Number Present", "passed": has_phone, "weight": "High"},
            {"check": "LinkedIn / GitHub / Portfolio URL", "passed": has_profile_link, "weight": "High"},
            {"check": "4+ Quantified Achievements (%, $, Scale)", "passed": metrics_count >= 4, "weight": "Critical"},
            {"check": "Chronological Timeline Dates Verified", "passed": has_timeline_dates, "weight": "High"},
            {
                "check": "Zero Passive Phrases & Pronouns",
                "passed": len(quality_res.get("weak_phrases_detected", [])) == 0
                and quality_res.get("pronoun_count", 0) == 0,
                "weight": "Medium",
            },
            {"check": "Optimal Word Count (380-900 words)", "passed": 380 <= word_count <= 900, "weight": "Medium"},
            {"check": "10+ Domain Keywords Extracted", "passed": len(skills) >= 10, "weight": "Critical"},
        ]

        subscore_breakdown = {
            "skills_match": {
                "score": round(skill_score, 1),
                "max": 30.0,
                "label": "Domain Skill Density",
            },
            "sections_structure": {
                "score": round(total_section_points, 1),
                "max": 22.0,
                "label": "Section Hierarchy & Structure",
            },
            "impact_metrics": {
                "score": round(impact_score, 1),
                "max": 20.0,
                "label": "Quantified Impact & Action Verbs",
            },
            "formatting_contact": {
                "score": round(contact_score + length_score, 1),
                "max": 28.0,
                "label": "Length & Contact Hygiene",
            },
        }

        # Honest Dynamic Strengths & Actionable Suggestions
        strengths: List[str] = []
        suggestions: List[str] = []

        if skill_score >= 22.5:
            strengths.append(
                f"Strong keyword breadth ({len(skills)} verified skills mapped to {industry_info['primary_industry_field']})."
            )
        else:
            missing_sample = ", ".join(industry_info.get("missing_domain_skills", [])[:4])
            suggestions.append(
                f"Low keyword match for {industry_info['primary_industry_field']}. Add missing skills like: {missing_sample}."
            )

        if section_scores.get("experience", 0) > 0 and has_timeline_dates:
            strengths.append("Structured Work Experience section with verified timeline dates.")
        else:
            suggestions.append(
                "Ensure a clear 'Work Experience' header with exact employment dates (Month/Year - Month/Year)."
            )

        if metrics_count >= 4:
            strengths.append(f"Strong measurable impact ({metrics_count} quantified outcomes detected).")
        else:
            suggestions.append(
                f"Only {metrics_count} real metrics found. Add revenue ($), percentage (%), or scale numbers to every role."
            )

        if len(found_verbs) >= 6 and not quality_res.get("weak_phrases_detected"):
            strengths.append(f"Executive action verb ownership ({', '.join(found_verbs[:5])}).")
        else:
            suggestions.append(
                "Eliminate passive phrasing ('worked on', 'responsible for') and lead bullets with strong verbs."
            )

        if has_email and has_phone and has_profile_link:
            strengths.append("Complete recruiter contact & professional profile links verified.")

        for rec in quality_res.get("recommendations", []):
            if rec not in suggestions and "Top-tier structural quality" not in rec:
                suggestions.append(rec)

        return {
            "ats_score": total_score,
            "rating": rating,
            "industry_classification": industry_info,
            "section_scores": {
                "skill_match": round((skill_score / 30.0) * 100.0, 1),
                "sections_completeness": round((total_section_points / 22.0) * 100.0, 1),
                "length_hygiene": round((length_score / 15.0) * 100.0, 1),
                "impact_metrics": round((impact_score / 20.0) * 100.0, 1),
                "formatting_contact": round((contact_score / 13.0) * 100.0, 1),
                "grammar_hygiene": quality_res["feature_breakdown"]["grammar_heuristics"],
            },
            "explainable_breakdown": subscore_breakdown,
            "audit_checks": audit_checks,
            "red_flags": red_flags,
            "strengths": strengths if strengths else ["Document readable by parser; review red flags to boost score."],
            "suggestions": suggestions[:6],
            "found_action_verbs": found_verbs,
            "metrics_count": metrics_count,
            "word_count": word_count,
        }
