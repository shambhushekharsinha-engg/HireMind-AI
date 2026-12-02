from app.main import app
from app.services.evaluation_engine import evaluation_engine
from app.services.kaggle_dataset_trainer import KaggleDatasetTrainer
from app.services.nlp_engine import NLPEngine
from fastapi.testclient import TestClient

client = TestClient(app)


def test_strict_ats_rejects_weak_and_unquantified_resumes():
    weak_resume = """
    John C. Smith
    I worked on python scripts and helped with database tasks from 2020 to 2024.
    I am a hardworking team player and go-getter responsible for testing.
    """
    res = evaluation_engine.evaluate_resume(weak_resume)
    assert res["ats_score"] < 45.0
    assert res["metrics_count"] == 0  # Calendar years 2020-2024 must NOT inflate metrics!
    assert len(res["red_flags"]) >= 3


def test_strict_ats_rewards_only_top_tier_resumes():
    top_tier_resume = """
    Alex Mercer
    San Francisco, CA | alex.mercer@example.com | (555) 234-5678 | linkedin.com/in/alexmercer | github.com/alexmercer

    Summary
    Principal Full-Stack & AI Systems Engineer with 6+ years architecting high-throughput distributed microservices, AWS cloud pipelines, and enterprise React platforms serving 500k+ monthly active users.

    Experience
    Senior Software Engineer | Apex Cloud Corp | Jan 2022 - Present
    - Architected FastAPI and Python microservices handling 120,000+ daily requests while reducing p95 API latency by 42% (from 410ms to 238ms).
    - Spearheaded Kubernetes and Docker container migration on AWS EKS, cutting annual cloud compute expenditure by $180k (34% savings).
    - Engineered Redis caching and PostgreSQL composite indexing, accelerating query throughput by 3.5x across 15M+ records.
    - Automated GitHub Actions CI/CD pipelines and pytest regression suites, slashing production release cycle duration by 55%.
    - Mentored 6 engineers and led system design reviews for real-time TypeScript and React telemetry dashboards.

    Software Engineer | Nova Data Systems | Jun 2019 - Dec 2021
    - Built event-driven ETL pipelines using Apache Kafka and Airflow, improving data ingestion reliability to 99.95% SLA.
    - Consolidated 14 legacy REST API services into modular microservices, eliminating 120+ hours of manual maintenance monthly.

    Projects
    HireMind AI Platform
    - Designed dual-tier AWS Bedrock & spaCy NLP engine achieving sub-50ms deterministic failover and 99.9% uptime.

    Education
    B.S. in Computer Science | State University | 2015 - 2019

    Skills
    Python, TypeScript, React, FastAPI, PostgreSQL, Redis, Docker, Kubernetes, AWS, Terraform, CI/CD, GitHub Actions, Apache Kafka, NLP, Machine Learning, System Design
    """
    res = evaluation_engine.evaluate_resume(top_tier_resume)
    assert res["ats_score"] >= 85.0
    assert res["metrics_count"] >= 5
    assert "Top" in res["rating"]


def test_multi_industry_skill_extraction_and_initial_guard():
    # Middle initial "C." must NOT falsely trigger C programming language
    healthcare_resume = "Dr. Elena C. Vance | Epic EHR, HIPAA Compliance, Clinical Trials, ICD-10, Biostatistics"
    hc_skills = NLPEngine.extract_skills(healthcare_resume)
    assert "Epic EHR" in hc_skills
    assert "HIPAA Compliance" in hc_skills
    assert "Clinical Trials" in hc_skills
    assert "C" not in hc_skills

    finance_resume = (
        "DCF Valuation, Financial Modeling, Bloomberg Terminal, GAAP, IFRS, FP&A, M&A, Six Sigma, SolidWorks"
    )
    fin_skills = NLPEngine.extract_skills(finance_resume)
    assert "DCF Valuation" in fin_skills
    assert "Financial Modeling" in fin_skills
    assert "GAAP" in fin_skills
    assert "Six Sigma" in fin_skills
    assert "SolidWorks" in fin_skills


def test_coach_recruiter_and_kaggle_bug_fixes():
    coach_res = client.post("/api/v1/coach/ask", json={"question": "How do I improve my ATS score?"})
    assert coach_res.status_code == 200
    assert "answer" in coach_res.json()

    rec_res = client.get("/api/v1/recruiter/candidates")
    assert rec_res.status_code == 200
    assert isinstance(rec_res.json(), list)

    csv_bytes = (
        b"Category,Resume_str\n"
        b'Finance,"Senior Analyst skilled in Financial Modeling, GAAP, and Excel VBA reducing reporting time by 30%"\n'
    )
    train_res = KaggleDatasetTrainer.train_from_csv_bytes(csv_bytes)
    assert train_res["status"] == "success"
    assert train_res["total_resumes_trained"] == 1


def test_v2_offer_negotiator_outreach_and_live_ats():
    offer_res = client.post(
        "/api/v2/ai/negotiate-offer",
        json={
            "company": "Stripe",
            "company_tier": "FAANG / Tier-1",
            "role_title": "Senior Software Engineer",
            "level": "Senior / L5",
            "base_salary": 195000,
            "annual_equity": 65000,
            "sign_on_bonus": 25000,
            "annual_bonus_pct": 15.0,
            "has_competing_offer": True,
        },
    )
    assert offer_res.status_code == 200
    offer_data = offer_res.json()
    assert offer_data["compensation_summary"]["year_1_total_comp"] > 300000
    assert "counter_offer_email" in offer_data

    outreach_res = client.post(
        "/api/v2/ai/generate-outreach",
        json={
            "candidate_name": "Alex Mercer",
            "target_company": "Anthropic",
            "target_role": "AI Systems Engineer",
            "recipient_name": "Sarah Chen",
            "resume_text": "Python, FastAPI, AWS, Docker, LLM, RAG",
            "key_achievement": "cut inference latency by 45% across 100k daily requests",
        },
    )
    assert outreach_res.status_code == 200
    out_data = outreach_res.json()
    assert out_data["linkedin_note_char_count"] <= 300
    assert "hiring_manager_cold_email" in out_data["channels"]

    live_ats_res = client.post(
        "/api/v2/resume/live-ats-score",
        json={"resume_text": "I worked on tasks from 2021 to 2024. Team player."},
    )
    assert live_ats_res.status_code == 200
    assert live_ats_res.json()["ats_score"] < 40.0
