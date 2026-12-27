"""Skill catalogue and role catalogue. Everything here is plain data plus small helpers, so role
suggestions and matching work without an AI key and always give the same answer for the same input."""
import re

# name: aliases. An alias starting with "=" is matched case-sensitively (e.g. "Excel" the product, not "excel" the verb).
SKILLS: dict[str, list[str]] = {
    "Python": ["python"], "Java": ["java"], "JavaScript": ["javascript", "=JS"], "TypeScript": ["typescript"],
    "C#": ["c#"], "C++": ["c++"], ".NET": [".net", "asp.net", "dotnet"], "Go": ["golang"], "PHP": ["php"], "Ruby on Rails": ["ruby on rails", "rails"],
    "Kotlin": ["kotlin"], "Swift": ["=Swift", "swiftui"], "Flutter": ["flutter"], "React Native": ["react native"],
    "React": ["react", "react.js", "reactjs"], "Angular": ["angular"], "Vue": ["vue", "vue.js"], "Next.js": ["next.js", "nextjs"],
    "HTML/CSS": ["html", "css", "html5", "css3"], "Node.js": ["node.js", "nodejs"], "Spring Boot": ["spring boot"], "Django": ["django"],
    "Flask": ["flask"], "FastAPI": ["fastapi"], "REST APIs": ["rest api", "rest apis", "restful"], "GraphQL": ["graphql"], "Microservices": ["microservices", "microservice"],
    "SQL": ["sql"], "PostgreSQL": ["postgresql", "postgres"], "MySQL": ["mysql"], "MongoDB": ["mongodb"], "Redis": ["redis"],
    "AWS": ["aws", "amazon web services"], "Azure": ["azure"], "Google Cloud": ["gcp", "google cloud"], "Docker": ["docker"], "Kubernetes": ["kubernetes", "k8s"],
    "Terraform": ["terraform"], "CI/CD": ["ci/cd", "continuous integration"], "Linux": ["linux"], "Git": ["git", "github", "gitlab"], "Jenkins": ["jenkins"],
    "Ansible": ["ansible"], "Monitoring": ["prometheus", "grafana", "datadog"], "Networking": ["=TCP/IP", "ccna", "network administration"],
    "Machine Learning": ["machine learning", "=ML"], "Deep Learning": ["deep learning"], "Generative AI": ["generative ai", "genai", "gen ai"], "LLMs": ["llm", "llms", "large language models", "large language model"],
    "RAG": ["=RAG", "retrieval augmented generation", "retrieval-augmented generation"], "LangChain": ["langchain"], "LangGraph": ["langgraph"], "AI Agents": ["ai agents", "ai agent", "agentic"],
    "Prompt Engineering": ["prompt engineering"], "OpenAI API": ["openai"], "Amazon Bedrock": ["bedrock"], "Hugging Face": ["hugging face", "huggingface"], "MCP": ["=MCP", "model context protocol"],
    "PyTorch": ["pytorch"], "TensorFlow": ["tensorflow"], "scikit-learn": ["scikit-learn", "sklearn"], "NLP": ["=NLP", "natural language processing"], "Computer Vision": ["computer vision", "opencv"],
    "MLOps": ["mlops", "mlflow"], "Vector Databases": ["vector database", "vector databases", "pinecone", "faiss", "pgvector", "chroma"],
    "Pandas/NumPy": ["pandas", "numpy"], "Statistics": ["statistics", "statistical analysis"], "Spark": ["=Spark", "pyspark"], "Airflow": ["airflow"], "Kafka": ["kafka"], "Snowflake": ["snowflake"], "Databricks": ["databricks"], "ETL": ["etl", "data pipelines", "data pipeline"], "dbt": ["dbt"],
    "Power BI": ["power bi", "powerbi"], "Tableau": ["tableau"], "Excel": ["=Excel", "ms excel", "advanced excel"], "Data Analysis": ["data analysis", "data analytics"],
    "Power Apps": ["power apps", "powerapps"], "Power Automate": ["power automate"], "Copilot Studio": ["copilot studio"], "Dataverse": ["dataverse"], "Dynamics 365": ["dynamics 365", "d365"], "SharePoint": ["sharepoint"], "Salesforce": ["salesforce"], "ServiceNow": ["servicenow"], "SAP": ["=SAP"],
    "Selenium": ["selenium"], "Playwright": ["playwright"], "Manual Testing": ["manual testing", "test cases"], "Test Automation": ["test automation", "automation testing"], "Cybersecurity": ["cybersecurity", "cyber security", "information security"], "SIEM": ["=SIEM", "splunk"], "Penetration Testing": ["penetration testing", "vapt"],
    "Figma": ["figma"], "UI Design": ["ui design", "ui/ux", "user interface design"], "UX Research": ["ux research", "user research", "usability testing"], "Photoshop": ["photoshop"], "Illustrator": ["=Illustrator", "adobe illustrator"], "Video Editing": ["video editing", "premiere pro", "after effects"],
    "Product Management": ["product management", "product roadmap"], "Project Management": ["project management", "=PMP"], "Agile/Scrum": ["agile", "scrum"], "Jira": ["jira"], "Business Analysis": ["business analysis", "requirements gathering"], "Stakeholder Management": ["stakeholder management"],
    "SEO": ["=SEO", "search engine optimization"], "Google Ads": ["google ads", "adwords", "ppc"], "Social Media Marketing": ["social media marketing", "social media"], "Content Writing": ["content writing", "copywriting"], "Email Marketing": ["email marketing"], "Google Analytics": ["google analytics", "ga4"], "Marketing Strategy": ["marketing strategy", "brand management"],
    "Sales": ["b2b sales", "inside sales", "=Sales"], "Lead Generation": ["lead generation"], "CRM": ["=CRM", "hubspot"], "Negotiation": ["negotiation"], "Account Management": ["account management", "key accounts"], "Customer Support": ["customer support", "customer service"], "Customer Success": ["customer success"],
    "Recruitment": ["recruitment", "talent acquisition", "recruiting"], "HR Operations": ["hr operations", "employee relations", "onboarding"], "Payroll": ["payroll"],
    "Accounting": ["accounting", "bookkeeping"], "Tally": ["=Tally", "tally erp", "tallyprime"], "GST/Taxation": ["=GST", "taxation"], "Financial Modelling": ["financial modelling", "financial modeling"], "Financial Analysis": ["financial analysis"], "Auditing": ["auditing", "internal audit"],
    "Supply Chain": ["supply chain", "logistics"], "Procurement": ["procurement"], "Operations Management": ["operations management"], "Teaching": ["teaching", "lesson planning"], "Curriculum Design": ["curriculum design", "instructional design"], "Data Entry": ["data entry"],
}


def _pattern(alias: str) -> re.Pattern:
    exact = alias.startswith("=")
    return re.compile(r"(?<![A-Za-z0-9+#])" + re.escape(alias.lstrip("=")) + r"(?![A-Za-z0-9+#])", 0 if exact else re.I)


_COMPILED = {name: [_pattern(a) for a in aliases] for name, aliases in SKILLS.items()}
_LOWER = {n.lower(): n for n in SKILLS} | {a.lstrip("=").lower(): n for n, al in SKILLS.items() for a in al}


def canonical(name: str) -> str:
    """Known spellings collapse to one name; anything else is kept as the user typed it."""
    name = " ".join(name.split())[:60]
    return _LOWER.get(name.lower(), name)


def find_skills(text: str, extra: list[str] = ()) -> list[str]:
    found = [n for n, pats in _COMPILED.items() if any(p.search(text) for p in pats)]
    return found + [e for e in extra if e not in SKILLS and _pattern(e).search(text)]


def _r(title, core, plus, *also):
    return {"title": title, "core": core, "plus": plus, "titles": [title, *also]}


ROLES = [
    _r("AI Engineer", ["Python", "LLMs", "Generative AI", "RAG"], ["LangChain", "LangGraph", "AI Agents", "AWS", "Azure", "Vector Databases", "Prompt Engineering", "OpenAI API", "Amazon Bedrock", "FastAPI", "MCP"], "Generative AI Engineer", "GenAI Developer", "LLM Engineer", "Applied AI Engineer", "Agentic AI Engineer"),
    _r("Machine Learning Engineer", ["Python", "Machine Learning", "Deep Learning"], ["PyTorch", "TensorFlow", "scikit-learn", "MLOps", "NLP", "Computer Vision", "AWS", "Docker"], "ML Engineer", "MLOps Engineer"),
    _r("Data Scientist", ["Python", "Machine Learning", "Statistics", "SQL"], ["Pandas/NumPy", "scikit-learn", "Data Analysis", "Deep Learning", "NLP"]),
    _r("Data Analyst", ["SQL", "Excel", "Data Analysis"], ["Power BI", "Tableau", "Python", "Statistics", "Pandas/NumPy"], "Business Intelligence Analyst", "BI Analyst", "Reporting Analyst"),
    _r("Data Engineer", ["Python", "SQL", "ETL"], ["Spark", "Airflow", "Kafka", "Snowflake", "Databricks", "AWS", "Azure", "dbt"], "ETL Developer", "Big Data Engineer"),
    _r("Python Developer", ["Python", "REST APIs", "SQL"], ["Django", "Flask", "FastAPI", "PostgreSQL", "Docker", "AWS", "Git"], "Python Engineer", "Python Backend Developer"),
    _r("Backend Developer", ["REST APIs", "SQL", "Microservices"], ["Java", "Python", "Node.js", "Go", ".NET", "Spring Boot", "Docker", "Kafka", "Redis", "AWS"], "Backend Engineer", "Software Engineer"),
    _r("Java Developer", ["Java", "Spring Boot", "SQL"], ["Microservices", "REST APIs", "Kafka", "Docker", "Kubernetes"], "Java Engineer"),
    _r(".NET Developer", ["C#", ".NET", "SQL"], ["Azure", "REST APIs", "Microservices", "Angular", "React"], "Dot Net Developer", "C# Developer"),
    _r("Frontend Developer", ["JavaScript", "React", "HTML/CSS"], ["TypeScript", "Next.js", "Angular", "Vue", "Figma", "Git"], "Frontend Engineer", "React Developer", "UI Developer"),
    _r("Full Stack Developer", ["JavaScript", "React", "Node.js", "SQL"], ["TypeScript", "MongoDB", "REST APIs", "HTML/CSS", "Docker", "AWS", "Python"], "Full Stack Engineer", "MERN Developer"),
    _r("Mobile App Developer", ["REST APIs", "Git"], ["Flutter", "React Native", "Kotlin", "Swift", "Java"], "Android Developer", "iOS Developer", "Flutter Developer"),
    _r("Cloud Engineer", ["AWS", "Linux", "Networking"], ["Azure", "Google Cloud", "Terraform", "Docker", "Kubernetes", "Python", "CI/CD"], "AWS Engineer", "Azure Engineer", "Cloud Developer", "AWS Developer"),
    _r("DevOps Engineer", ["CI/CD", "Docker", "Kubernetes", "Linux"], ["Terraform", "AWS", "Azure", "Jenkins", "Ansible", "Monitoring", "Git"], "Site Reliability Engineer", "SRE", "Platform Engineer"),
    _r("Power Platform Developer", ["Power Apps", "Power Automate", "Dataverse"], ["Copilot Studio", "Power BI", "SharePoint", "Dynamics 365", "SQL", "Azure"], "Power Apps Developer", "Dynamics 365 Developer", "Copilot Studio Developer"),
    _r("Salesforce Developer", ["Salesforce", "CRM"], ["JavaScript", "REST APIs", "Agile/Scrum"], "Salesforce Administrator"),
    _r("QA Engineer", ["Manual Testing", "Test Automation"], ["Selenium", "Playwright", "Java", "Python", "REST APIs", "Jira"], "Test Engineer", "SDET", "Automation Tester"),
    _r("Security Analyst", ["Cybersecurity", "Networking"], ["SIEM", "Penetration Testing", "Linux", "Python"], "Cyber Security Analyst", "SOC Analyst"),
    _r("Product Manager", ["Product Management", "Stakeholder Management"], ["Agile/Scrum", "Data Analysis", "Jira", "UX Research", "SQL"], "Product Owner"),
    _r("Project Manager", ["Project Management", "Stakeholder Management", "Agile/Scrum"], ["Jira", "Excel", "Operations Management"], "Scrum Master", "Delivery Manager"),
    _r("Business Analyst", ["Business Analysis", "Excel", "Stakeholder Management"], ["SQL", "Power BI", "Jira", "Agile/Scrum", "Data Analysis"]),
    _r("UI/UX Designer", ["Figma", "UI Design"], ["UX Research", "Photoshop", "Illustrator", "HTML/CSS"], "Product Designer", "UX Designer", "UI Designer"),
    _r("Graphic Designer", ["Photoshop", "Illustrator"], ["Figma", "Video Editing", "Social Media Marketing"], "Visual Designer"),
    _r("Digital Marketing Executive", ["SEO", "Google Ads", "Social Media Marketing"], ["Google Analytics", "Email Marketing", "Content Writing", "Marketing Strategy"], "Digital Marketer", "Performance Marketer", "Marketing Manager", "SEO Specialist"),
    _r("Content Writer", ["Content Writing", "SEO"], ["Social Media Marketing", "Email Marketing"], "Copywriter", "Content Strategist"),
    _r("Sales Executive", ["Sales", "Lead Generation"], ["CRM", "Negotiation", "Account Management", "Excel"], "Business Development Executive", "Sales Manager", "Account Executive"),
    _r("Customer Support Executive", ["Customer Support"], ["CRM", "Customer Success", "Excel"], "Customer Success Manager", "Support Specialist"),
    _r("HR Executive", ["Recruitment", "HR Operations"], ["Payroll", "Excel"], "HR Generalist", "Talent Acquisition Specialist", "Recruiter"),
    _r("Accountant", ["Accounting", "Excel"], ["Tally", "GST/Taxation", "Auditing", "SAP", "Payroll"], "Accounts Executive"),
    _r("Financial Analyst", ["Financial Analysis", "Excel"], ["Financial Modelling", "Accounting", "Power BI", "SQL", "Statistics"], "Finance Analyst"),
    _r("Operations Manager", ["Operations Management", "Stakeholder Management"], ["Supply Chain", "Procurement", "Excel", "Project Management", "SAP"], "Supply Chain Analyst", "Operations Executive"),
    _r("Teacher", ["Teaching"], ["Curriculum Design", "Content Writing"], "Instructional Designer", "Trainer"),
]


def suggest_roles(skills: list[str], limit: int = 6) -> list[dict]:
    have = {canonical(s) for s in skills}
    out = []
    for r in ROLES:
        core = [s for s in r["core"] if s in have]
        plus = [s for s in r["plus"] if s in have]
        if not core and len(plus) < 2:
            continue
        # Core skills carry most of the weight; four extras is as good as knowing them all.
        fit = 0.7 * len(core) / len(r["core"]) + 0.3 * min(len(plus), 4) / min(len(r["plus"]), 4)
        out.append({
            "title": r["title"], "fit": round(fit * 100), "have": core + plus,
            "learn": ([s for s in r["core"] if s not in have] + [s for s in r["plus"] if s not in have])[:3],
        })
    return sorted(out, key=lambda x: -x["fit"])[:limit]


def titles_for(role: str) -> list[str]:
    for r in ROLES:
        if r["title"].lower() == role.lower():
            return r["titles"]
    return [role]
