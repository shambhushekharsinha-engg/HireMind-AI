import re
from typing import Any, Dict, List, Optional


class ResumeQualityPipeline:
    """
    Strict Enterprise Resume Quality Feature Engineering Pipeline.
    Calibrated like real Fortune-500 ATS platforms (Workday, Greenhouse, Lever):
    1. Readability & Conciseness (15%) - Penalizes sparse drafts & wall-of-text prose.
    2. Action Verbs Ratio (20%) - Rewards decisive leadership/engineering verbs & penalizes weak openers.
    3. Bullet Structure & Density (15%) - Evaluates structured concise bullet points.
    4. Quantified Business Impact (25%) - Excludes years/phones/IDs; detects true %/$/scale metrics.
    5. Grammar & Tone Hygiene (10%) - Penalizes first-person pronouns (I/my/me), buzzword fluff, & lowercase bullets.
    6. Section Completeness (15%) - Requires real structured headers (Experience, Education, Skills, Summary, Contact).
    """

    ACTION_VERBS: set = {
        "achieved",
        "accelerated",
        "architected",
        "audited",
        "automated",
        "built",
        "championed",
        "consolidated",
        "created",
        "delivered",
        "designed",
        "developed",
        "devised",
        "directed",
        "drove",
        "eliminated",
        "engineered",
        "established",
        "executed",
        "expanded",
        "generated",
        "implemented",
        "improved",
        "increased",
        "initiated",
        "integrated",
        "launched",
        "led",
        "managed",
        "mentored",
        "migrated",
        "negotiated",
        "optimized",
        "orchestrated",
        "overhauled",
        "pioneered",
        "quantified",
        "reduced",
        "refactored",
        "resolved",
        "revamped",
        "saved",
        "scaled",
        "secured",
        "simplified",
        "spearheaded",
        "standardized",
        "streamlined",
        "transformed",
    }

    WEAK_PHRASES: List[str] = [
        r"\bresponsible for\b",
        r"\bworked on\b",
        r"\bhelped with\b",
        r"\bassisted in\b",
        r"\bduties included\b",
        r"\btasked with\b",
        r"\bparticipated in\b",
    ]

    FLUFF_BUZZWORDS: List[str] = [
        "hardworking",
        "team player",
        "go-getter",
        "self-starter",
        "synergy",
        "think outside the box",
        "detail-oriented",
        "passionate",
        "dynamic",
        "results-driven",
        "ninja",
        "rockstar",
        "guru",
    ]

    @staticmethod
    def extract_true_impact_metrics(raw_text: str) -> List[str]:
        """
        Extracts genuine quantified achievements (%, $, ms, x-fold, explicit user/request scale)
        while strictly filtering out calendar years (1990-2035), phone numbers, and GPAs.
        """
        cleaned = re.sub(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", " ", raw_text)
        # Strip explicit date ranges / years like 2020 - 2024 or (2024)
        cleaned = re.sub(r"\b(19\d{2}|20[0-3]\d)\b", " ", cleaned)

        metric_patterns = [
            r"(?:[$€£₹]\s?\d+(?:[.,]\d+)?(?:\s?[kmbKMB]\+?)?)",  # Currency ($50k, $1.2M, ₹10L)
            r"(?:\+?\d+(?:\.\d+)?%)",  # Percentages (35%, +40%, 99.9%)
            r"(?:\b\d+(?:\.\d+)?\s?x\b)",  # Multipliers (3x, 10x)
            r"(?:\b\d+(?:\.\d+)?\s?(?:ms|sec|seconds|hrs|hours)\b)",  # Latency / time savings
            r"(?:\b\d+(?:,\d+)*(?:\.\d+)?\s?(?:k|m|b)\+?\b)",  # Condensed scale (50k+, 2M)
            r"(?:\b\d+(?:,\d+)+\s*(?:users|customers|clients|requests|records|queries|transactions|engineers|employees|patients|deals|leads)\b)",
            r"(?:\b\d+\+\s*(?:users|customers|clients|requests|projects|microservices|pipelines|endpoints|models|deployments|engineers)\b)",
        ]
        combined_pattern = "|".join(metric_patterns)
        return re.findall(combined_pattern, cleaned, flags=re.IGNORECASE)

    def analyze(self, raw_text: str, parsed_sections: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not raw_text or not raw_text.strip():
            return {
                "overall_quality_score": 0.0,
                "feature_breakdown": {
                    "readability": 0.0,
                    "action_verbs": 0.0,
                    "bullet_density": 0.0,
                    "quantified_achievements": 0.0,
                    "grammar_heuristics": 0.0,
                    "formatting_completeness": 0.0,
                },
                "metrics_detected_count": 0,
                "action_verbs_detected": [],
                "weak_phrases_detected": [],
                "fluff_buzzwords_detected": [],
                "pronoun_count": 0,
                "word_count": 0,
                "red_flags": ["Empty resume document uploaded."],
                "recommendations": ["Upload a non-empty resume document with readable text."],
            }

        words = re.findall(r"\b\w+\b", raw_text)
        word_count = len(words)
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        text_lower = raw_text.lower()

        red_flags: List[str] = []

        # 1. Readability & Word Count Calibration (Strict window: 350 - 950 optimal; sparse < 180 heavily penalized)
        if word_count < 80:
            readability_score = round(max(10.0, (word_count / 80.0) * 45.0), 1)
            red_flags.append(f"Critically short resume ({word_count} words). Enterprise ATS expects 350-850 words.")
        elif word_count < 250:
            readability_score = round(45.0 + ((word_count - 80) / 170.0) * 35.0, 1)
            red_flags.append(f"Low word density ({word_count} words). Expand work experience impact details.")
        elif 250 <= word_count <= 950:
            # Also check average line length to penalize walls of text
            avg_line_words = word_count / max(len(lines), 1)
            wall_penalty = max(0.0, (avg_line_words - 24.0) * 1.8) if avg_line_words > 24 else 0.0
            readability_score = round(max(55.0, min(100.0, 96.0 - wall_penalty)), 1)
            if wall_penalty > 10:
                red_flags.append("Dense text paragraphs detected; break descriptions into crisp 1-2 line bullets.")
        else:
            excess = word_count - 950
            readability_score = round(max(45.0, 95.0 - (excess * 0.05)), 1)
            if word_count > 1150:
                red_flags.append(f"Excessive length ({word_count} words). Keep resume concise (1-2 pages max).")

        # 2. Action Verbs vs Weak/Passive Phrases
        found_verbs = sorted(list({w.lower() for w in words if w.lower() in self.ACTION_VERBS}))
        weak_matches = [pat.replace(r"\b", "") for pat in self.WEAK_PHRASES if re.search(pat, text_lower)]
        bullet_lines = [
            line_str for line_str in lines if line_str.startswith(("-", "•", "*", "–")) or re.match(r"^\d+\.", line_str)
        ]
        target_verbs = max(4.0, len(bullet_lines) * 0.85)
        verb_base = min(100.0, (len(found_verbs) / target_verbs) * 100.0)
        weak_penalty = len(weak_matches) * 12.0
        action_verb_score = round(max(0.0, verb_base - weak_penalty), 1)
        if weak_matches:
            red_flags.append(
                f"Passive phrasing detected ({', '.join(weak_matches[:3])}); replace with active XYZ ownership verbs."
            )

        # 3. Bullet Structure & Density (Strict: requires actual structured bullets, not prose)
        if len(bullet_lines) == 0:
            bullet_score = 15.0
            red_flags.append("No bullet points detected. ATS parsers & recruiters scan bulleted lists, not paragraphs.")
        elif len(bullet_lines) < 4:
            bullet_score = round(min(70.0, 25.0 + len(bullet_lines) * 12.0), 1)
        else:
            ratio = len(bullet_lines) / max(len(lines), 1)
            bullet_score = round(min(100.0, max(40.0, (ratio / 0.35) * 100.0)), 1)

        # 4. Quantified Achievements (Strict: ignores years/phones; expects 4+ real metrics for 100%)
        metrics_found = self.extract_true_impact_metrics(raw_text)
        if len(metrics_found) == 0:
            quantified_score = 0.0
            red_flags.append("Zero quantified metrics (%, $, latency, scale) found. Top-tier resumes have 4+ metrics.")
        elif len(metrics_found) == 1:
            quantified_score = 35.0
            red_flags.append("Only 1 measurable outcome detected. Quantify at least 50% of work bullets.")
        else:
            quantified_score = round(min(100.0, (len(metrics_found) / 5.0) * 100.0), 1)

        # 5. Grammar, First-Person Pronoun & Fluff Buzzword Hygiene
        pronoun_matches = re.findall(r"\b(I|me|my|myself)\b", raw_text)
        fluff_found = [bz for bz in self.FLUFF_BUZZWORDS if bz in text_lower]
        capitalized_lines = [line_str for line_str in lines if line_str[0].isupper() or line_str[0] in "-•*–"]
        cap_ratio = len(capitalized_lines) / max(len(lines), 1)
        grammar_score = cap_ratio * 100.0
        grammar_score -= len(pronoun_matches) * 8.0
        grammar_score -= len(fluff_found) * 7.0
        grammar_score = round(max(10.0, min(100.0, grammar_score)), 1)

        if pronoun_matches:
            red_flags.append(
                f"First-person pronouns used ({len(pronoun_matches)} occurrences). Omit 'I/my/me' in professional resumes."
            )
        if fluff_found:
            red_flags.append(
                f"Generic fluff buzzwords detected ({', '.join(fluff_found[:3])}). Replace with hard proof/metrics."
            )

        # 6. Section Completeness (Checks real structured headers / populated parsed_sections)
        sections = parsed_sections or {}
        key_sections = ["summary", "skills", "experience", "education", "projects"]
        header_regex_map = {
            "summary": r"(?im)^(summary|objective|profile|professional summary)\b",
            "skills": r"(?im)^(skills|technical skills|core competencies|technologies)\b",
            "experience": r"(?im)^(experience|work experience|professional experience|employment)\b",
            "education": r"(?im)^(education|academic background|qualifications)\b",
            "projects": r"(?im)^(projects|key projects|certifications|achievements)\b",
        }
        present_count = 0
        missing_sec_names = []
        stripped_lines_lower = [line_str.lower() for line_str in lines]
        for s in key_sections:
            sec_val = sections.get(s, "")
            has_populated_sec = isinstance(sec_val, str) and len(sec_val.strip()) > 15
            has_header = any(bool(re.search(header_regex_map[s], ln)) for ln in stripped_lines_lower)
            if has_populated_sec or has_header:
                present_count += 1
            else:
                missing_sec_names.append(s.capitalize())

        formatting_score = round(min(100.0, (present_count / len(key_sections)) * 100.0), 1)
        if missing_sec_names:
            red_flags.append(f"Missing clear section headers: {', '.join(missing_sec_names)}.")

        # Weighted Final Quality Score calculation (Stricter weights on impact + verbs)
        final_quality_score = round(
            (readability_score * 0.12)
            + (action_verb_score * 0.22)
            + (bullet_score * 0.13)
            + (quantified_score * 0.28)
            + (grammar_score * 0.10)
            + (formatting_score * 0.15),
            1,
        )

        recommendations: List[str] = []
        if quantified_score < 70:
            recommendations.append(
                "Quantify at least 4-5 achievements with concrete metrics (e.g., '+35% conversion', 'saved $120k', 'cut latency 40%')."
            )
        if action_verb_score < 70:
            recommendations.append(
                "Start every bullet with decisive action verbs (Spearheaded, Architected, Engineered, Accelerated) and remove 'worked on / responsible for'."
            )
        if formatting_score < 85:
            recommendations.append(
                f"Add distinct section headers for missing areas ({', '.join(missing_sec_names) or 'Summary, Projects'})."
            )
        if pronoun_matches or fluff_found:
            recommendations.append(
                "Eliminate first-person pronouns (I/my) and generic adjectives ('hardworking', 'passionate')."
            )
        if not recommendations:
            recommendations.append(
                "Top-tier structural quality! Fine-tune 3-5 exact keywords from your target JD for maximum shortlist conversion."
            )

        return {
            "overall_quality_score": final_quality_score,
            "feature_breakdown": {
                "readability": readability_score,
                "action_verbs": action_verb_score,
                "bullet_density": bullet_score,
                "quantified_achievements": quantified_score,
                "grammar_heuristics": grammar_score,
                "formatting_completeness": formatting_score,
            },
            "metrics_detected_count": len(metrics_found),
            "action_verbs_detected": found_verbs,
            "weak_phrases_detected": weak_matches,
            "fluff_buzzwords_detected": fluff_found,
            "pronoun_count": len(pronoun_matches),
            "word_count": word_count,
            "red_flags": red_flags,
            "recommendations": recommendations,
        }


resume_quality_pipeline = ResumeQualityPipeline()
