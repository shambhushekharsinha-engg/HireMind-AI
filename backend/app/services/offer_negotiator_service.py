from typing import Any, Dict


class OfferNegotiatorService:
    """
    Total Compensation Analyzer, Market Percentile Benchmarking & Counter-Offer Strategy Engine.
    """

    MARKET_BANDS_USD = {
        "Junior / L3": {"p50": 128000, "p75": 152000, "p90": 182000},
        "Mid / L4": {"p50": 175000, "p75": 212000, "p90": 255000},
        "Senior / L5": {"p50": 245000, "p75": 305000, "p90": 375000},
        "Staff / L6": {"p50": 340000, "p75": 430000, "p90": 540000},
    }

    TIER_MULTIPLIER = {
        "FAANG / Tier-1": 1.18,
        "Series B-D Growth": 1.00,
        "Enterprise / Fortune 500": 0.94,
        "Seed / Early Startup": 0.85,
    }

    EQUITY_LIQUIDITY_FACTOR = {
        "FAANG / Tier-1": 1.00,
        "Enterprise / Fortune 500": 0.95,
        "Series B-D Growth": 0.65,
        "Seed / Early Startup": 0.35,
    }

    @classmethod
    def evaluate_and_strategize(
        cls,
        company: str,
        company_tier: str,
        role_title: str,
        level: str,
        base_salary: float,
        annual_equity: float,
        sign_on_bonus: float,
        annual_bonus_pct: float,
        location_tier: str = "Tier-1 Hub",
        has_competing_offer: bool = False,
        years_experience: float = 4.0,
    ) -> Dict[str, Any]:
        band = cls.MARKET_BANDS_USD.get(level, cls.MARKET_BANDS_USD["Mid / L4"])
        tier_mult = cls.TIER_MULTIPLIER.get(company_tier, 1.0)
        loc_mult = 1.08 if "Tier-1" in location_tier else 0.92 if "Tier-2" in location_tier else 0.96

        adj_p50 = round(band["p50"] * tier_mult * loc_mult)
        adj_p75 = round(band["p75"] * tier_mult * loc_mult)
        adj_p90 = round(band["p90"] * tier_mult * loc_mult)

        annual_cash_bonus = round(base_salary * (max(0.0, annual_bonus_pct) / 100.0))
        liquidity_factor = cls.EQUITY_LIQUIDITY_FACTOR.get(company_tier, 0.8)
        risk_adjusted_equity = round(annual_equity * liquidity_factor)

        year_1_tc = round(base_salary + annual_cash_bonus + annual_equity + sign_on_bonus)
        recurring_tc = round(base_salary + annual_cash_bonus + annual_equity)
        risk_adjusted_tc = round(base_salary + annual_cash_bonus + risk_adjusted_equity)

        # Percentile position estimation
        if recurring_tc >= adj_p90:
            percentile_num = 92
            verdict = "Top-Decile Offer (P90+) — Negotiate Sign-On & Refreshers"
        elif recurring_tc >= adj_p75:
            percentile_num = 78
            verdict = "Strong Above-Market Offer (P75+) — Target 6-10% Equity/Sign-On Upside"
        elif recurring_tc >= adj_p50:
            percentile_num = 56
            verdict = "Market-Median Offer (P50-P74) — High Room to Push Toward P75"
        else:
            percentile_num = max(18, int((recurring_tc / max(adj_p50, 1)) * 48))
            verdict = "Below-Market Offer (< P50) — Immediate Counter-Offer Strongly Advised"

        # Leverage Score (0 - 100)
        leverage = 42
        if has_competing_offer:
            leverage += 28
        if years_experience >= 5:
            leverage += 14
        elif years_experience >= 3:
            leverage += 8
        if recurring_tc < adj_p75:
            leverage += 10
        leverage = min(98, leverage)

        # Counter-offer recommendation
        target_tc = adj_p75 if recurring_tc < adj_p75 else adj_p90
        gap_to_target = max(10000, target_tc - recurring_tc)
        rec_base_bump = round(min(base_salary * 0.12, max(8000, gap_to_target * 0.35)), -2)
        rec_sign_on_bump = round(min(50000, max(15000, gap_to_target * 0.45)), -2)
        rec_equity_bump = round(max(10000, gap_to_target * 0.40), -2)
        projected_upside = round(rec_base_bump + rec_sign_on_bump + rec_equity_bump)

        competing_clause = (
            "While I am currently evaluating another competing final-stage offer with a higher cash & equity package, "
            if has_competing_offer
            else "Based on current P75 market compensation benchmarks and the immediate systems impact I can deliver, "
        )

        counter_email = f"""Subject: {role_title} Offer — Compensation Discussion ({company})

Hi [Recruiter Name],

Thank you again for sharing the formal {role_title} ({level}) offer with {company}. I am genuinely excited about the team's technical roadmap and the opportunity to contribute right away.

I carefully reviewed the total package (${base_salary:,.0f} base, ${annual_equity:,.0f}/yr equity, ${sign_on_bonus:,.0f} sign-on). {competing_clause}{company} remains my clear #1 choice.

To align the package with market benchmarks for my {years_experience:.0f}+ years of specialized impact and close the gap toward my target range, could we explore adjusting the structure to:
• Base Salary: ${base_salary + rec_base_bump:,.0f} (+${rec_base_bump:,.0f})
• Annual Equity / RSU Grant: ${annual_equity + rec_equity_bump:,.0f}/yr (+${rec_equity_bump:,.0f}/yr)
• Sign-On Bonus: ${sign_on_bonus + rec_sign_on_bump:,.0f} (+${rec_sign_on_bump:,.0f} to bridge vested year-1 comp)

If we can get close to these numbers, I am ready to sign promptly and start onboarding. Let me know when you have 10 minutes to connect!

Best regards,
[Your Name]"""

        talking_points = [
            f"Anchor on Total Compensation (${target_tc:,.0f}+), never reveal your current or previous salary.",
            f"Ask for a ${sign_on_bonus + rec_sign_on_bump:,.0f} Sign-On Bonus if base salary band is capped at {level}.",
            f"In {company_tier}, {'liquid RSUs carry 100% cash equivalence' if liquidity_factor >= 0.9 else 'private paper equity carries illiquidity risk — negotiate harder on guaranteed cash'} (risk-adjusted equity: ${risk_adjusted_equity:,.0f}/yr).",
            "Always pause after stating your counter number and ask: 'What flexibility does compensation have on the sign-on and equity levers?'",
        ]

        return {
            "company": company,
            "role_title": role_title,
            "level": level,
            "compensation_summary": {
                "year_1_total_comp": year_1_tc,
                "annualized_recurring_comp": recurring_tc,
                "annual_cash_bonus": annual_cash_bonus,
                "risk_adjusted_equity": risk_adjusted_equity,
                "risk_adjusted_recurring_comp": risk_adjusted_tc,
            },
            "market_benchmarks": {
                "p50": adj_p50,
                "p75": adj_p75,
                "p90": adj_p90,
                "estimated_percentile": percentile_num,
                "verdict": verdict,
            },
            "negotiation_strategy": {
                "leverage_score": leverage,
                "recommended_base_target": round(base_salary + rec_base_bump),
                "recommended_equity_target": round(annual_equity + rec_equity_bump),
                "recommended_sign_on_target": round(sign_on_bonus + rec_sign_on_bump),
                "projected_year_1_upside": projected_upside,
            },
            "counter_offer_email": counter_email,
            "call_talking_points": talking_points,
        }
