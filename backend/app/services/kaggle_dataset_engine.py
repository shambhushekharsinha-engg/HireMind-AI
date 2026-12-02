from typing import Any, Dict, List

# Enterprise Multi-Domain Taxonomy Matrix across 15+ Global Career Verticals
INDUSTRY_FIELDS_TAXONOMY = {
    "software_engineering": {
        "domain_name": "Software Engineering & Architecture",
        "core_skills": [
            "Python",
            "Java",
            "TypeScript",
            "JavaScript",
            "React",
            "FastAPI",
            "Node.js",
            "SQL",
            "PostgreSQL",
            "Docker",
            "Microservices",
            "REST API",
            "System Design",
            "Git",
        ],
        "recommended_roles": ["Senior Software Engineer", "Full-Stack Engineer", "Backend Systems Architect"],
        "benchmark_ats_weight": 0.35,
    },
    "data_science_ai": {
        "domain_name": "Data Science, Machine Learning & Generative AI",
        "core_skills": [
            "Python",
            "PyTorch",
            "TensorFlow",
            "scikit-learn",
            "Pandas",
            "NumPy",
            "NLP",
            "LLM",
            "RAG",
            "Generative AI",
            "LangChain",
            "SQL",
            "Apache Spark",
            "MLOps",
        ],
        "recommended_roles": ["Machine Learning Engineer", "AI Systems Engineer", "Data Scientist"],
        "benchmark_ats_weight": 0.40,
    },
    "cloud_devops": {
        "domain_name": "Cloud Infrastructure, DevOps & SRE",
        "core_skills": [
            "AWS",
            "Azure",
            "GCP",
            "Docker",
            "Kubernetes",
            "Terraform",
            "Ansible",
            "CI/CD",
            "Linux",
            "Bash",
            "Prometheus",
            "Grafana",
            "OpenTelemetry",
        ],
        "recommended_roles": ["Cloud Solutions Architect", "Site Reliability Engineer (SRE)", "DevOps Engineer"],
        "benchmark_ats_weight": 0.38,
    },
    "cybersecurity": {
        "domain_name": "Cybersecurity, AppSec & InfoSec",
        "core_skills": [
            "Penetration Testing",
            "Ethical Hacking",
            "SIEM",
            "Splunk",
            "Wireshark",
            "OWASP",
            "Zero Trust",
            "IAM Security",
            "Incident Response",
            "SOC 2",
            "ISO 27001",
            "Cryptography",
        ],
        "recommended_roles": ["Security Engineer", "SOC Lead", "Application Security Architect"],
        "benchmark_ats_weight": 0.36,
    },
    "mobile_development": {
        "domain_name": "Mobile Application Engineering",
        "core_skills": [
            "React Native",
            "Flutter",
            "Swift",
            "SwiftUI",
            "Kotlin",
            "Jetpack Compose",
            "Android SDK",
            "iOS Development",
            "SQLite",
            "Firebase",
        ],
        "recommended_roles": ["Senior iOS Engineer", "Senior Android Engineer", "Cross-Platform Mobile Lead"],
        "benchmark_ats_weight": 0.35,
    },
    "product_design": {
        "domain_name": "Product Management & UI/UX Design",
        "core_skills": [
            "Product Management",
            "Product Strategy",
            "Product Roadmap",
            "Figma",
            "Design Systems",
            "UI/UX Design",
            "User Research",
            "A/B Testing",
            "OKRs",
            "SQL",
            "Jira",
            "Mixpanel",
        ],
        "recommended_roles": ["Senior Product Manager", "Lead Product Designer", "Technical Product Manager"],
        "benchmark_ats_weight": 0.34,
    },
    "finance_accounting": {
        "domain_name": "Finance, Investment Banking & Accounting",
        "core_skills": [
            "Financial Modeling",
            "DCF Valuation",
            "FP&A",
            "GAAP",
            "IFRS",
            "Bloomberg Terminal",
            "Risk Management",
            "Budgeting & Forecasting",
            "Microsoft Excel",
            "Excel VBA",
            "Auditing",
            "SQL",
        ],
        "recommended_roles": ["Financial Analyst", "Investment Banking Associate", "FP&A Manager"],
        "benchmark_ats_weight": 0.38,
    },
    "marketing_growth": {
        "domain_name": "Digital Marketing, SEO & Growth",
        "core_skills": [
            "Digital Marketing",
            "SEO",
            "SEM",
            "Google Analytics",
            "Google Ads",
            "Meta Ads",
            "HubSpot",
            "Content Marketing",
            "Copywriting",
            "CRO",
            "Email Marketing",
            "A/B Testing",
        ],
        "recommended_roles": ["Growth Marketing Manager", "SEO & Demand Gen Lead", "Performance Marketer"],
        "benchmark_ats_weight": 0.32,
    },
    "sales_crm": {
        "domain_name": "Enterprise Sales, CRM & Business Development",
        "core_skills": [
            "Salesforce",
            "CRM",
            "B2B Sales",
            "SaaS Sales",
            "Enterprise Sales",
            "Pipeline Management",
            "Account Management",
            "Negotiation",
            "Lead Generation",
            "RevOps",
            "Customer Success",
        ],
        "recommended_roles": ["Account Executive", "Sales Development Lead", "Customer Success Manager"],
        "benchmark_ats_weight": 0.32,
    },
    "hr_talent": {
        "domain_name": "Human Resources & Talent Acquisition",
        "core_skills": [
            "Talent Acquisition",
            "Technical Recruiting",
            "Workday",
            "HRIS",
            "Employee Relations",
            "Compensation & Benefits",
            "Onboarding",
            "Performance Management",
            "DEI Strategy",
            "Employer Branding",
        ],
        "recommended_roles": ["Technical Recruiter", "HR Business Partner", "Talent Acquisition Lead"],
        "benchmark_ats_weight": 0.32,
    },
    "healthcare_clinical": {
        "domain_name": "Healthcare, Clinical Operations & Biotech",
        "core_skills": [
            "EMR/EHR",
            "Epic EHR",
            "HIPAA Compliance",
            "Clinical Trials",
            "Patient Care",
            "ICD-10 Coding",
            "Biostatistics",
            "FDA/GMP Compliance",
            "Pharmacology",
            "Public Health",
        ],
        "recommended_roles": [
            "Clinical Operations Specialist",
            "Healthcare Data Analyst",
            "Clinical Research Coordinator",
        ],
        "benchmark_ats_weight": 0.36,
    },
    "legal_compliance": {
        "domain_name": "Legal, Regulatory & Corporate Governance",
        "core_skills": [
            "Contract Drafting",
            "Corporate Governance",
            "GDPR Compliance",
            "Intellectual Property",
            "Litigation",
            "Legal Research",
            "Regulatory Compliance",
            "Due Diligence",
            "M&A",
        ],
        "recommended_roles": ["Corporate Counsel", "Compliance Officer", "Legal Operations Manager"],
        "benchmark_ats_weight": 0.36,
    },
    "operations_supply_chain": {
        "domain_name": "Supply Chain, Logistics & Operations",
        "core_skills": [
            "Supply Chain Management",
            "Logistics",
            "Procurement",
            "Inventory Optimization",
            "Lean Manufacturing",
            "Six Sigma",
            "Kaizen",
            "SAP ERP",
            "ERP Systems",
            "Budgeting & Forecasting",
        ],
        "recommended_roles": ["Operations Manager", "Supply Chain Analyst", "Six Sigma Process Lead"],
        "benchmark_ats_weight": 0.34,
    },
    "core_engineering": {
        "domain_name": "Mechanical, Electrical & Civil Engineering",
        "core_skills": [
            "AutoCAD",
            "SolidWorks",
            "ANSYS",
            "MATLAB",
            "CATIA",
            "Revit",
            "BIM",
            "PLC/SCADA",
            "PCB Design",
            "Embedded Systems",
            "Robotics",
        ],
        "recommended_roles": [
            "Mechanical Design Engineer",
            "Embedded Systems Engineer",
            "Controls & Automation Engineer",
        ],
        "benchmark_ats_weight": 0.36,
    },
}


class KaggleDatasetEngine:
    @classmethod
    def detect_industry_field(cls, resume_skills: List[str], text: str) -> Dict[str, Any]:
        text_lower = (text or "").lower()
        skills_set = {s.lower() for s in (resume_skills or [])}

        domain_scores: Dict[str, int] = {}
        for domain_key, domain_info in INDUSTRY_FIELDS_TAXONOMY.items():
            matched_count = 0
            for skill in domain_info["core_skills"]:
                if skill.lower() in skills_set or skill.lower() in text_lower:
                    matched_count += 1
            domain_scores[domain_key] = matched_count

        best_domain_key = max(domain_scores, key=domain_scores.get)
        # If no strong skill signal exists, avoid pretending high software engineering match
        if domain_scores[best_domain_key] == 0:
            best_domain_key = "software_engineering"

        best_domain = INDUSTRY_FIELDS_TAXONOMY[best_domain_key]
        matched_skills = [s for s in best_domain["core_skills"] if s.lower() in skills_set or s.lower() in text_lower]
        missing_core = [s for s in best_domain["core_skills"] if s not in matched_skills][:6]

        return {
            "primary_industry_field": best_domain["domain_name"],
            "field_code": best_domain_key,
            "detected_domain_skills": matched_skills,
            "missing_domain_skills": missing_core,
            "recommended_roles": best_domain["recommended_roles"],
            "domain_coverage_percentage": round((len(matched_skills) / len(best_domain["core_skills"])) * 100, 1),
            "benchmark_dataset_reference": "HireMind 14-Sector Multi-Industry Taxonomy Benchmark v4.0",
        }
