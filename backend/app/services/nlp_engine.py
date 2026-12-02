import re
from typing import Dict, List, Set

# Lazy-loaded spaCy model to prevent 6-10s startup overhead and 150MB RAM spike during boot
nlp = None
_spacy_attempted = False


def get_nlp():
    global nlp, _spacy_attempted
    if _spacy_attempted:
        return nlp
    _spacy_attempted = True
    try:
        import spacy

        try:
            nlp = spacy.load("en_core_web_sm")
        except Exception:
            nlp = spacy.load("en")
    except Exception:
        nlp = None
    return nlp


# Canonical Skill Normalization Dictionary Map across 16+ Industry Verticals
# (Alias -> Canonical Name)
SKILL_ALIASES: Dict[str, str] = {
    # --- 1. Machine Learning, Deep Learning, Data Science & Generative AI ---
    "pytorch": "PyTorch",
    "py torch": "PyTorch",
    "torch": "PyTorch",
    "py-torch": "PyTorch",
    "tensorflow": "TensorFlow",
    "tf": "TensorFlow",
    "keras": "Keras",
    "scikit-learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
    "catboost": "CatBoost",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scipy": "SciPy",
    "matplotlib": "Matplotlib",
    "seaborn": "Seaborn",
    "plotly": "Plotly",
    "huggingface": "Hugging Face",
    "hugging face": "Hugging Face",
    "transformers": "Transformers",
    "spacy": "spaCy",
    "nltk": "NLTK",
    "opencv": "OpenCV",
    "yolo": "YOLO",
    "langchain": "LangChain",
    "langgraph": "LangGraph",
    "llamaindex": "LlamaIndex",
    "llm": "LLM",
    "llms": "LLM",
    "large language models": "LLM",
    "generative ai": "Generative AI",
    "genai": "Generative AI",
    "prompt engineering": "Prompt Engineering",
    "fine-tuning": "Model Fine-Tuning",
    "lora": "LoRA/QLoRA",
    "qlora": "LoRA/QLoRA",
    "rlhf": "RLHF",
    "rag": "RAG",
    "retrieval augmented generation": "RAG",
    "faiss": "FAISS",
    "chromadb": "ChromaDB",
    "pinecone": "Pinecone",
    "weaviate": "Weaviate",
    "qdrant": "Qdrant",
    "vector db": "Vector DB",
    "vector database": "Vector DB",
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "deep learning": "Deep Learning",
    "dl": "Deep Learning",
    "nlp": "NLP",
    "natural language processing": "NLP",
    "computer vision": "Computer Vision",
    "mlops": "MLOps",
    "mlflow": "MLflow",
    "kubeflow": "Kubeflow",
    "weights & biases": "Weights & Biases",
    "wandb": "Weights & Biases",
    "openai api": "OpenAI API",
    "anthropic claude": "Anthropic Claude",
    "aws bedrock": "AWS Bedrock",
    "amazon bedrock": "AWS Bedrock",
    "sagemaker": "AWS SageMaker",
    "vertex ai": "Google Vertex AI",
    # --- 2. Data Engineering & Analytics ---
    "apache spark": "Apache Spark",
    "pyspark": "PySpark",
    "spark": "Apache Spark",
    "kafka": "Apache Kafka",
    "apache kafka": "Apache Kafka",
    "airflow": "Apache Airflow",
    "apache airflow": "Apache Airflow",
    "dbt": "dbt",
    "snowflake": "Snowflake",
    "databricks": "Databricks",
    "bigquery": "BigQuery",
    "redshift": "AWS Redshift",
    "hadoop": "Hadoop",
    "etl": "ETL/ELT",
    "elt": "ETL/ELT",
    "data warehousing": "Data Warehousing",
    "data modeling": "Data Modeling",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "tableau": "Tableau",
    "looker": "Looker",
    "excel": "Microsoft Excel",
    "vba": "Excel VBA",
    "sas": "SAS",
    "stata": "Stata",
    "spss": "SPSS",
    "a/b testing": "A/B Testing",
    "statistical analysis": "Statistical Analysis",
    "hypothesis testing": "Hypothesis Testing",
    # --- 3. Programming Languages ---
    "python": "Python",
    "python3": "Python",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "golang": "Go",
    "go": "Go",
    "rust": "Rust",
    "java": "Java",
    "c++": "C++",
    "cpp": "C++",
    "c#": "C#",
    "csharp": "C#",
    ".net": ".NET",
    "dotnet": ".NET",
    "asp.net": "ASP.NET",
    "php": "PHP",
    "ruby": "Ruby",
    "ruby on rails": "Ruby on Rails",
    "swift": "Swift",
    "kotlin": "Kotlin",
    "sql": "SQL",
    "pl/sql": "PL/SQL",
    "t-sql": "T-SQL",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "sass": "SASS/SCSS",
    "scss": "SASS/SCSS",
    "bash": "Bash",
    "shell": "Shell",
    "powershell": "PowerShell",
    "scala": "Scala",
    "dart": "Dart",
    "elixir": "Elixir",
    "solidity": "Solidity",
    "matlab": "MATLAB",
    # --- 4. Web, Mobile & Backend Frameworks ---
    "react": "React",
    "react.js": "React",
    "reactjs": "React",
    "react native": "React Native",
    "flutter": "Flutter",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "vue": "Vue.js",
    "vue.js": "Vue.js",
    "vuejs": "Vue.js",
    "nuxt": "Nuxt.js",
    "angular": "Angular",
    "angularjs": "Angular",
    "svelte": "Svelte",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "express": "Express.js",
    "express.js": "Express.js",
    "nestjs": "NestJS",
    "fastapi": "FastAPI",
    "flask": "Flask",
    "django": "Django",
    "laravel": "Laravel",
    "spring boot": "Spring Boot",
    "spring": "Spring Boot",
    "bootstrap": "Bootstrap",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "tailwind css": "Tailwind CSS",
    "redux": "Redux",
    "graphql": "GraphQL",
    "grpc": "gRPC",
    "websockets": "WebSockets",
    "rest api": "REST API",
    "rest apis": "REST API",
    "restful api": "REST API",
    "restful apis": "REST API",
    "restful microservices": "Microservices",
    "microservices": "Microservices",
    "system design": "System Design",
    "distributed systems": "Distributed Systems",
    "data structures": "Data Structures",
    "algorithms": "Algorithms",
    "android sdk": "Android SDK",
    "ios development": "iOS Development",
    "swiftui": "SwiftUI",
    "jetpack compose": "Jetpack Compose",
    # --- 5. Databases, Caching & Messaging ---
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "psql": "PostgreSQL",
    "mysql": "MySQL",
    "sqlite": "SQLite",
    "mongodb": "MongoDB",
    "mongo": "MongoDB",
    "redis": "Redis",
    "elasticsearch": "Elasticsearch",
    "opensearch": "OpenSearch",
    "oracle": "Oracle DB",
    "dynamodb": "DynamoDB",
    "cassandra": "Cassandra",
    "neo4j": "Neo4j",
    "supabase": "Supabase",
    "firebase": "Firebase",
    "rabbitmq": "RabbitMQ",
    "celery": "Celery",
    # --- 6. Cloud, DevOps, SRE & Observability ---
    "aws": "AWS",
    "amazon web services": "AWS",
    "aws lambda": "AWS Lambda",
    "ec2": "AWS EC2",
    "s3": "AWS S3",
    "ecs": "AWS ECS",
    "eks": "AWS EKS",
    "cloudformation": "AWS CloudFormation",
    "azure": "Azure",
    "microsoft azure": "Azure",
    "gcp": "GCP",
    "google cloud": "GCP",
    "google cloud platform": "GCP",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "helm": "Helm",
    "terraform": "Terraform",
    "ansible": "Ansible",
    "pulumi": "Pulumi",
    "ci/cd": "CI/CD",
    "jenkins": "Jenkins",
    "github actions": "GitHub Actions",
    "gitlab ci": "GitLab CI",
    "argocd": "ArgoCD",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "linux": "Linux",
    "nginx": "Nginx",
    "apache": "Apache",
    "prometheus": "Prometheus",
    "grafana": "Grafana",
    "datadog": "Datadog",
    "opentelemetry": "OpenTelemetry",
    "new relic": "New Relic",
    # --- 7. QA, Testing & Security ---
    "pytest": "pytest",
    "jest": "Jest",
    "cypress": "Cypress",
    "playwright": "Playwright",
    "selenium": "Selenium",
    "junit": "JUnit",
    "tdd": "TDD",
    "unit testing": "Unit Testing",
    "penetration testing": "Penetration Testing",
    "ethical hacking": "Ethical Hacking",
    "siem": "SIEM",
    "splunk": "Splunk",
    "wireshark": "Wireshark",
    "burp suite": "Burp Suite",
    "owasp": "OWASP",
    "soc": "SOC Operations",
    "soc 2": "SOC 2",
    "iso 27001": "ISO 27001",
    "zero trust": "Zero Trust",
    "iam": "IAM Security",
    "oauth": "OAuth 2.0",
    "jwt": "JWT",
    "cryptography": "Cryptography",
    "incident response": "Incident Response",
    "vulnerability assessment": "Vulnerability Assessment",
    # --- 8. Product Management & UI/UX Design ---
    "product management": "Product Management",
    "product strategy": "Product Strategy",
    "product roadmap": "Product Roadmap",
    "okr": "OKRs",
    "okrs": "OKRs",
    "kpi": "KPI Tracking",
    "kpis": "KPI Tracking",
    "jira": "Jira",
    "confluence": "Confluence",
    "asana": "Asana",
    "notion": "Notion",
    "user stories": "User Stories",
    "user research": "User Research",
    "wireframing": "Wireframing",
    "prototyping": "Prototyping",
    "figma": "Figma",
    "sketch": "Sketch",
    "adobe xd": "Adobe XD",
    "photoshop": "Adobe Photoshop",
    "illustrator": "Adobe Illustrator",
    "design systems": "Design Systems",
    "ui/ux": "UI/UX Design",
    "ux design": "UI/UX Design",
    "mixpanel": "Mixpanel",
    "amplitude": "Amplitude",
    "product analytics": "Product Analytics",
    "go-to-market": "Go-To-Market (GTM)",
    "gtm": "Go-To-Market (GTM)",
    # --- 9. Finance, Banking, FinTech & Accounting ---
    "financial modeling": "Financial Modeling",
    "dcf": "DCF Valuation",
    "valuation": "Valuation",
    "gaap": "GAAP",
    "ifrs": "IFRS",
    "accounting": "Accounting",
    "auditing": "Auditing",
    "taxation": "Taxation",
    "bloomberg terminal": "Bloomberg Terminal",
    "quickbooks": "QuickBooks",
    "sap fico": "SAP FICO",
    "risk management": "Risk Management",
    "risk analysis": "Risk Analysis",
    "credit analysis": "Credit Analysis",
    "portfolio management": "Portfolio Management",
    "investment banking": "Investment Banking",
    "mergers & acquisitions": "M&A",
    "fp&a": "FP&A",
    "budgeting": "Budgeting & Forecasting",
    "forecasting": "Budgeting & Forecasting",
    "quantitative modeling": "Quantitative Modeling",
    "algorithmic trading": "Algorithmic Trading",
    "kyc": "KYC/AML",
    "aml": "KYC/AML",
    # --- 10. Marketing, Growth, Content & SEO ---
    "digital marketing": "Digital Marketing",
    "seo": "SEO",
    "sem": "SEM",
    "google analytics": "Google Analytics",
    "ga4": "Google Analytics",
    "google ads": "Google Ads",
    "meta ads": "Meta Ads",
    "facebook ads": "Meta Ads",
    "hubspot": "HubSpot",
    "mailchimp": "Mailchimp",
    "content marketing": "Content Marketing",
    "copywriting": "Copywriting",
    "social media marketing": "Social Media Marketing",
    "email marketing": "Email Marketing",
    "conversion rate optimization": "CRO",
    "cro": "CRO",
    "brand management": "Brand Management",
    "market research": "Market Research",
    "growth hacking": "Growth Strategy",
    # --- 11. Sales, CRM & Business Development ---
    "salesforce": "Salesforce",
    "crm": "CRM",
    "b2b sales": "B2B Sales",
    "saas sales": "SaaS Sales",
    "enterprise sales": "Enterprise Sales",
    "lead generation": "Lead Generation",
    "cold outreach": "Cold Outreach",
    "account management": "Account Management",
    "pipeline management": "Pipeline Management",
    "negotiation": "Negotiation",
    "contract negotiation": "Contract Negotiation",
    "business development": "Business Development",
    "revenue operations": "RevOps",
    "revops": "RevOps",
    "customer success": "Customer Success",
    # --- 12. Human Resources & Talent Acquisition ---
    "talent acquisition": "Talent Acquisition",
    "recruiting": "Recruiting",
    "technical recruiting": "Technical Recruiting",
    "workday": "Workday",
    "hris": "HRIS",
    "employee relations": "Employee Relations",
    "compensation & benefits": "Compensation & Benefits",
    "payroll": "Payroll Management",
    "onboarding": "Onboarding",
    "performance management": "Performance Management",
    "diversity & inclusion": "DEI Strategy",
    "employer branding": "Employer Branding",
    "organizational development": "Organizational Development",
    # --- 13. Healthcare, Clinical & Biotech ---
    "emr": "EMR/EHR",
    "ehr": "EMR/EHR",
    "epic": "Epic EHR",
    "hipaa": "HIPAA Compliance",
    "clinical trials": "Clinical Trials",
    "patient care": "Patient Care",
    "icd-10": "ICD-10 Coding",
    "medical billing": "Medical Billing",
    "biostatistics": "Biostatistics",
    "fda compliance": "FDA/GMP Compliance",
    "gmp": "FDA/GMP Compliance",
    "pharmacology": "Pharmacology",
    "public health": "Public Health",
    # --- 14. Legal & Regulatory Compliance ---
    "contract drafting": "Contract Drafting",
    "corporate governance": "Corporate Governance",
    "gdpr": "GDPR Compliance",
    "intellectual property": "Intellectual Property",
    "litigation": "Litigation",
    "legal research": "Legal Research",
    "regulatory compliance": "Regulatory Compliance",
    "due diligence": "Due Diligence",
    "paralegal": "Paralegal Operations",
    # --- 15. Operations, Supply Chain & Core Engineering ---
    "supply chain": "Supply Chain Management",
    "logistics": "Logistics",
    "procurement": "Procurement",
    "inventory management": "Inventory Optimization",
    "lean manufacturing": "Lean Manufacturing",
    "six sigma": "Six Sigma",
    "kaizen": "Kaizen",
    "sap": "SAP ERP",
    "erp": "ERP Systems",
    "autocad": "AutoCAD",
    "solidworks": "SolidWorks",
    "ansys": "ANSYS",
    "catia": "CATIA",
    "revit": "Revit",
    "bim": "BIM",
    "plc": "PLC/SCADA",
    "scada": "PLC/SCADA",
    "pcb design": "PCB Design",
    "embedded systems": "Embedded Systems",
    "iot": "IoT",
    "robotics": "Robotics",
    # --- 16. Methodologies & Core Leadership Competencies ---
    "agile": "Agile",
    "scrum": "Scrum",
    "kanban": "Kanban",
    "project management": "Project Management",
    "program management": "Program Management",
    "stakeholder management": "Stakeholder Management",
    "cross-functional leadership": "Cross-Functional Leadership",
    "leadership": "Leadership",
    "mentoring": "Mentoring",
    "public speaking": "Public Speaking",
    "conflict resolution": "Conflict Resolution",
    "change management": "Change Management",
    "strategic planning": "Strategic Planning",
}

# Skills requiring strict explicit mention (case-sensitive / non-initial guard)
STRICT_UPPERCASE_OR_CONTEXT_SKILLS: Dict[str, str] = {
    "C": "C",
    "R": "R",
}


class NLPEngine:
    @staticmethod
    def extract_candidate_name(text: str) -> str:
        """Extracts candidate name using spaCy PERSON NER with heuristic fallback."""
        if not text:
            return ""

        lines = [line.strip() for line in text.split("\n") if line.strip()]
        top_text = "\n".join(lines[:10])

        # 1. spaCy NER PERSON detection (lazy-loaded)
        nlp_model = get_nlp()
        if nlp_model:
            try:
                doc = nlp_model(top_text)
                for ent in doc.ents:
                    if ent.label_ == "PERSON":
                        raw_name = ent.text.strip().split("\n")[0].strip()
                        clean_name = re.sub(r"[^A-Za-z\.\'\s-]", "", raw_name).strip()
                        words = clean_name.split()
                        if 2 <= len(words) <= 4 and not re.search(
                            r"(engineer|developer|manager|designer|architect|resume|cv|summary|experience|analyst|director)",
                            clean_name,
                            re.I,
                        ):
                            return clean_name.title()
            except Exception:
                pass

        # 2. Heuristic fallback: First non-contact non-header line
        header_keywords = {
            "resume",
            "curriculum",
            "vitae",
            "summary",
            "profile",
            "contact",
            "experience",
            "education",
            "skills",
            "projects",
            "engineer",
            "developer",
            "analyst",
            "manager",
        }
        for line in lines[:5]:
            line_lower = line.lower()
            if any(kw in line_lower for kw in header_keywords):
                continue
            if (
                re.search(r"[\w\.-]+@[\w\.-]+\.\w+", line)
                or re.search(r"\d{3}", line)
                or "http" in line_lower
                or "linkedin" in line_lower
            ):
                continue
            words = line.split()
            if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z\.\'-]+$", w) for w in words):
                return line.title()

        return "Candidate"

    @staticmethod
    def extract_skills(text: str) -> List[str]:
        """Extracts canonical skills across 16+ industry verticals without single-letter initial false positives."""
        if not text:
            return []

        text_lower = " " + text.lower() + " "
        found_skills: Set[str] = set()

        for alias, canonical_name in SKILL_ALIASES.items():
            escaped_alias = re.escape(alias)
            pattern = r"(?<=[\s,./()\-:;\"'\[\]•|])" + escaped_alias + r"(?=[\s,./()\-:;\"'\[\]|]|$)"
            if re.search(pattern, text_lower):
                found_skills.add(canonical_name)

        # Careful matching for single-letter programming languages (C, R)
        # Prevents matching initials like "John C. Smith" or "R. Johnson"
        if re.search(r"(?:^|[\s,;/(\[])C(?=[,\s;)/\]]|$)(?!\.)", text) and not re.search(
            r"\b[A-Z][a-z]+\s+C\.?\s+[A-Z][a-z]+", text
        ):
            # Also accept explicit C/C++ or "C programming"
            if re.search(r"(\bC\s*/\s*C\+\+|\bC\s+language|\bC\s+programming|,\s*C\s*,|Skills:.*\bC\b)", text):
                found_skills.add("C")

        if re.search(
            r"(\bR\s+programming|\bR\s+language|\bRStudio|,\s*R\s*,|Python\s*(?:,|/|and)\s*R\b|\bR\s*(?:,|/|and)\s*Python\b)",
            text,
            re.I,
        ):
            found_skills.add("R")

        return sorted(list(found_skills))

    @staticmethod
    def extract_contact_info(text: str) -> Dict[str, str]:
        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
        phone_match = re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text)
        github_match = re.search(r"(github\.com/[\w\-]+)", text, re.IGNORECASE)
        linkedin_match = re.search(r"(linkedin\.com/in/[\w\-]+)", text, re.IGNORECASE)

        candidate_name = NLPEngine.extract_candidate_name(text)

        return {
            "name": candidate_name,
            "email": email_match.group(0) if email_match else "",
            "phone": phone_match.group(0) if phone_match else "",
            "github": github_match.group(0) if github_match else "",
            "linkedin": linkedin_match.group(0) if linkedin_match else "",
        }

    @staticmethod
    def detect_experience_years(text: str) -> float:
        matches = re.findall(r"(\d+(?:\.\d+)?)\s*(?:\+)?\s*(?:years?|yrs?)", text, re.IGNORECASE)
        if matches:
            try:
                numbers = [float(m) for m in matches]
                return max(numbers)
            except ValueError:
                pass
        return 0.0

    @staticmethod
    def detect_education_level(text: str) -> str:
        text_lower = text.lower()
        if re.search(r"\b(ph\.?d|doctorate|md|jd)\b", text_lower):
            return "Doctorate / Advanced Professional Degree"
        elif re.search(r"\b(m\.?tech|master|mba|ms|m\.?s|mca|msc)\b", text_lower):
            return "Master's Degree"
        elif re.search(r"\b(b\.?tech|bachelor|bs|b\.?s|b\.?a|bba|bca|bsc|b\.?e)\b", text_lower):
            return "Bachelor's Degree"
        elif re.search(r"\b(diploma|associate)\b", text_lower):
            return "Diploma / Associate"
        return "Not Specified"
