"""
constants.py - Central store for all lookup dictionaries and mappings used across the pipeline.
"""

# ──────────────────────────────────────────────
# Comprehensive skills database
# ──────────────────────────────────────────────
SKILLS_DB = [
    # Programming Languages
    "python", "java", "javascript", "typescript", "golang", "go", "rust",
    "c++", "c#", "kotlin", "swift", "scala", "matlab", "ruby", "php",
    "r", "perl", "haskell", "elixir", "dart", "julia", "vba",
    "node.js", "nodejs",

    # Web & API Frameworks
    "fastapi", "flask", "django", "express", "express.js", "spring boot", "spring",
    "rest api", "restful api", "graphql", "grpc", "websocket",
    "react", "react.js", "next.js", "vue.js", "angular", "svelte",
    "html", "css", "sass", "tailwindcss", "bootstrap",

    # Databases & Storage
    "sql", "nosql", "mysql", "postgresql", "mongodb", "sqlite", "oracle", "mssql",
    "redis", "elasticsearch", "cassandra", "dynamodb", "firestore",
    "neo4j", "arangodb", "graph database", "vector database",
    "qdrant", "pinecone", "weaviate", "chroma",

    # Data & Analytics
    "excel", "tableau", "power bi", "looker", "metabase", "dbt",
    "data analysis", "data visualization", "data modeling", "data wrangling",
    "statistics", "probability", "a/b testing", "hypothesis testing",
    "pandas", "numpy", "matplotlib", "seaborn", "plotly", "scipy",

    # Data Engineering & Big Data
    "spark", "pyspark", "hadoop", "hive", "kafka", "airflow", "luigi",
    "databricks", "snowflake", "redshift", "bigquery", "azure synapse",
    "etl", "elt", "data pipeline", "data warehouse", "data lake",
    "flink", "apache beam",

    # Machine Learning & AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "reinforcement learning", "generative ai",
    "scikit-learn", "sklearn",
    "tensorflow", "keras", "pytorch", "xgboost", "lightgbm", "catboost",
    "hugging face", "transformers", "bert", "gpt", "llm", "llms",
    "langchain", "llamaindex", "llama index", "embeddings", "rag",
    "retrieval augmented generation", "fine-tuning", "prompt engineering",
    "stable diffusion", "object detection", "yolo",
    "mlflow", "kubeflow", "mlops", "model deployment", "model serving",
    "feature engineering", "hyperparameter tuning", "cross-validation",

    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud",
    "docker", "kubernetes", "terraform", "ansible", "helm",
    "github actions", "ci/cd", "jenkins", "gitlab ci", "circleci",
    "linux", "bash", "shell scripting", "powershell",
    "git", "github", "gitlab", "bitbucket",
    "serverless", "lambda", "cloud functions",

    # Testing & QA
    "unit testing", "integration testing", "pytest", "junit", "selenium",
    "cypress", "playwright", "test driven development", "tdd", "bdd",

    # Security
    "cybersecurity", "penetration testing", "ethical hacking", "owasp",
    "siem", "soc", "network security", "encryption", "oauth", "jwt",

    # Mobile
    "android", "ios", "react native", "flutter",

    # Agile & Project Management
    "agile", "scrum", "kanban", "jira", "confluence", "trello",
    "project management", "product management",

    # Communication & Soft Skills
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "time management", "presentation",

    # Domain-specific
    "finance", "fintech", "banking", "healthcare", "e-commerce",
    "supply chain", "logistics", "erp", "sap", "crm", "salesforce",
]

# ──────────────────────────────────────────────
# Known job roles / titles
# ──────────────────────────────────────────────
ROLES = [
    "data analyst", "data scientist", "data engineer", "ml engineer",
    "machine learning engineer", "software engineer", "software developer",
    "backend developer", "frontend developer", "full stack developer",
    "full-stack developer", "devops engineer", "cloud engineer",
    "ai engineer", "nlp engineer", "business analyst", "product manager",
    "research engineer", "security engineer", "qa engineer",
    "mobile developer", "android developer", "ios developer",
    "site reliability engineer", "sre", "platform engineer",
]

# ──────────────────────────────────────────────
# Education keywords
# ──────────────────────────────────────────────
EDUCATION_KEYWORDS = [
    "b.tech", "btech", "b.e", "be", "bachelor", "b.sc", "bsc",
    "m.tech", "mtech", "m.e", "me", "master", "m.sc", "msc", "mba",
    "phd", "ph.d", "doctorate", "associate", "diploma", "b.a", "ba", "m.a", "ma",
]

# ──────────────────────────────────────────────
# Resume section heading patterns
# ──────────────────────────────────────────────
SECTION_KEYWORDS = {
    "skills": ["skills", "technical skills", "core competencies", "expertise", "tools", "technologies", "tech stack"],
    "experience": ["experience", "work experience", "professional experience", "employment", "internship", "career history"],
    "education": ["education", "academic background", "qualifications", "academics"],
    "projects": ["projects", "personal projects", "academic projects", "key projects"],
    "certifications": ["certifications", "certificates", "licenses", "achievements", "awards"],
    "summary": ["summary", "profile", "objective", "about me", "professional summary", "overview"],
}

# ──────────────────────────────────────────────
# Skill synonym / normalization map
# ──────────────────────────────────────────────
SKILL_SYNONYMS = {
    # Python
    "py": "python",
    "python3": "python",
    "python 3": "python",
    "python2": "python",

    # ML Libraries
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "tensorflow 2": "tensorflow",
    "tf": "tensorflow",
    "torch": "pytorch",
    "hf": "hugging face",
    "huggingface": "hugging face",

    # Data Tools
    "powerbi": "power bi",
    "ms excel": "excel",
    "microsoft excel": "excel",
    "google bigquery": "bigquery",

    # Databases
    "ms sql": "mssql",
    "sql server": "mssql",
    "microsoft sql server": "mssql",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "mongo db": "mongodb",
    "elastic": "elasticsearch",

    # Cloud
    "gcp": "google cloud",
    "google cloud platform": "google cloud",
    "amazon web services": "aws",
    "amazon aws": "aws",
    "microsoft azure": "azure",
    "azure cloud": "azure",

    # APIs
    "rest": "rest api",
    "restful": "rest api",
    "restful api": "rest api",
    "rest apis": "rest api",

    # AI/NLP
    "natural language processing": "nlp",
    "llama index": "llamaindex",
    "retrieval augmented generation": "rag",
    "large language model": "llm",
    "large language models": "llms",
    "gen ai": "generative ai",
    "genai": "generative ai",

    # JavaScript ecosystem
    "node.js": "nodejs",
    "node js": "nodejs",
    "react.js": "react",
    "reactjs": "react",
    "vue": "vue.js",
    "vuejs": "vue.js",
    "angularjs": "angular",
    "nextjs": "next.js",

    # Agile
    "agile methodology": "agile",
    "scrum methodology": "scrum",

    # DevOps
    "k8s": "kubernetes",
    "gh actions": "github actions",
    "github action": "github actions",
    "cd/ci": "ci/cd",
    "ci cd": "ci/cd",

    # Other
    "golang": "go",
    "shell": "bash",
    "shell script": "bash",
    "shell scripting": "bash",
    "ms powerpoint": "presentation",
    "power point": "presentation",
}
