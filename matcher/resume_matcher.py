"""
Scores job descriptions against Het's two resumes using sentence-transformers.
Tags each job with which resume scored higher and the match %.
"""
from config.settings import MIN_MATCH_SCORE, H1B_KEYWORDS, NO_H1B_KEYWORDS, STAFFING_BLACKLIST, EXCLUDE_TITLE_KEYWORDS, NON_STARTUP_BLACKLIST, OVERQUALIFIED_KEYWORDS, MAX_JOB_AGE_DAYS
from datetime import datetime, timezone

RESUME_AI_ML = """
Het B. Trivedi — Data Scientist (AI & Machine Learning) at Citi.
LLM-powered analytics assistant using Azure OpenAI, embeddings, vector search, RAG pipelines,
semantic retrieval, metadata filtering, prompt engineering. Gradient boosted model on 1.8M client
interaction records, 85% ROC-AUC, Python scikit-learn on Databricks. ETL pipelines Azure Data Factory,
SQL, Azure Databricks. Clustering algorithms, MLflow model lifecycle, automated Databricks workflows,
retraining, batch scoring, model monitoring. NLP pipelines, 3M tweets, spaCy, TF-IDF, FastText,
LDA topic modeling. CatBoost LightGBM patient readmission prediction, PySpark ADLS.
FastAPI Flask APIs AWS EC2 S3 SageMaker low-latency ML serving. Feature store Pandas PySpark AWS Glue.
ETL AWS Lambda Glue Spark. DynamoDB NoSQL CI/CD GitHub Actions.
Skills: Python NumPy Pandas scikit-learn PyTorch R SQL Git Jupyter Apache Spark JSON.
RAG LangChain Vector Search Embeddings FAISS Azure OpenAI Prompt Engineering.
ETL ELT Azure Databricks Data Factory AWS Glue S3 Lambda EC2 SageMaker.
PostgreSQL MySQL MS SQL Server MongoDB Firebase DynamoDB.
Power BI Tableau Looker Google Data Studio Plotly SHAP QlikView.
MLflow CI/CD Azure DevOps model monitoring drift detection.
MS Applied Data Science Syracuse University.
"""

RESUME_DA = """
Het Trivedi — Data Scientist (Analytics & AI) at Citi.
AI-driven analytical pipelines Python Pandas NumPy SQL credit transaction datasets risk analytics
anomaly detection lending workflows. Automated ETL pipelines API-driven ingestion structured
semi-structured data centralized data warehouse tables data quality governance reporting.
Power BI dashboards self-service analytics KPI tracking portfolio performance credit risk.
Predictive modeling statistical analysis workflow bottlenecks automation decision-making.
RAG pipelines validation frameworks insight reliability reducing unsupported model outputs.
Gradient-boosted ML models 0.80 ROC-AUC 150+ features 1M records. Azure Databricks PySpark SQL ADLS Gen2.
Tableau Power BI dashboards predictive risk scores operational KPIs.
Python SQL data transformation pipelines high-volume transactional datasets enterprise analytics.
ETL workflows automated validation SQL transformations. Tableau KPI monitoring financial operations.
ARIMA LSTM energy demand forecasting 90% accuracy IoT sensor data Tableau Plotly dashboards.
Linear regression health insurance R2=0.74 Tableau Seaborn dashboards demographic trends.
Skills: Python NumPy Pandas scikit-learn PyTorch R SQL Git Jupyter Apache Spark JSON.
ETL ELT Data Lakes Data Warehousing Azure Databricks Synapse AWS Glue S3 RDS.
Power BI Tableau Looker Google Data Studio Plotly QlikView KPI Reporting.
Regression Classification Time-Series RandomForest NLP Deep Learning Statistical A/B Testing.
PostgreSQL MySQL MS SQL Server MongoDB Django Spark RDD Firebase.
MS Applied Data Science Syracuse University.
"""

ROLE_KEYWORDS = [
    "data scientist", "machine learning", "ml engineer", "ai engineer",
    "nlp", "llm", "rag", "generative ai", "analytics engineer",
    "data engineer", "applied scientist", "mlops", "databricks",
    "python", "pytorch", "scikit-learn", "etl", "pipeline",
    "azure", "aws", "sagemaker", "power bi", "tableau",
]

try:
    from sentence_transformers import SentenceTransformer, util
    _model      = SentenceTransformer("all-MiniLM-L6-v2")
    _emb_ai_ml  = _model.encode(RESUME_AI_ML, convert_to_tensor=True)
    _emb_da     = _model.encode(RESUME_DA,     convert_to_tensor=True)
    USE_EMBEDDINGS = True
    print("[Matcher] sentence-transformers ready.")
except ImportError:
    USE_EMBEDDINGS = False
    print("[Matcher] Falling back to keyword matching.")


def _keyword_score(text: str) -> float:
    t = text.lower()
    hits = sum(1 for kw in ROLE_KEYWORDS if kw in t)
    return min(hits / (len(ROLE_KEYWORDS) * 0.15), 1.0)


def score_both_resumes(title: str, description: str):
    """Returns (best_score, resume_label, score_aiml, score_da)."""
    combined = f"{title} {description}"[:2000]
    if USE_EMBEDDINGS:
        job_emb = _model.encode(combined, convert_to_tensor=True)
        s_ai_ml = (float(util.cos_sim(_emb_ai_ml, job_emb)[0][0]) + 1) / 2
        s_da    = (float(util.cos_sim(_emb_da,     job_emb)[0][0]) + 1) / 2
    else:
        s_ai_ml = _keyword_score(combined)
        s_da    = _keyword_score(combined)

    if s_ai_ml >= s_da:
        return round(s_ai_ml, 4), "AI/ML Resume", round(s_ai_ml, 4), round(s_da, 4)
    else:
        return round(s_da, 4), "Data Analytics Resume", round(s_ai_ml, 4), round(s_da, 4)


def has_h1b(text: str) -> bool:
    t = text.lower()
    return any(kw in t for kw in H1B_KEYWORDS)


def is_staffing(company: str, description: str) -> bool:
    combined = (company + " " + description).lower()
    return any(kw in combined for kw in STAFFING_BLACKLIST)


def is_non_startup(company: str) -> bool:
    c = company.lower()
    return any(kw in c for kw in NON_STARTUP_BLACKLIST)


def is_too_senior(title: str) -> bool:
    t = title.lower()
    return any(kw in t for kw in EXCLUDE_TITLE_KEYWORDS)


def is_overqualified(description: str) -> bool:
    d = description.lower()
    return any(kw in d for kw in OVERQUALIFIED_KEYWORDS)


def no_h1b_sponsorship(description: str) -> bool:
    """Return True if job explicitly excludes H1B / requires USC or green card."""
    d = description.lower()
    return any(kw in d for kw in NO_H1B_KEYWORDS)


def is_too_old(posted_at) -> bool:
    """Return True if job was posted more than MAX_JOB_AGE_DAYS ago."""
    if not posted_at:
        return False  # no date = keep it
    try:
        if isinstance(posted_at, str):
            posted_at = datetime.fromisoformat(posted_at.replace("Z", "+00:00"))
        age_days = (datetime.now(timezone.utc) - posted_at).days
        return age_days > MAX_JOB_AGE_DAYS
    except Exception:
        return False


def filter_and_score(jobs: list[dict]) -> list[dict]:
    results = []
    for job in jobs:
        company = job.get("company", "")
        desc    = job.get("description", "")
        title   = job.get("title", "")

        if is_staffing(company, desc):
            continue

        if is_non_startup(company):
            continue

        if is_too_senior(title):
            continue

        if is_overqualified(desc):
            continue

        if no_h1b_sponsorship(desc):
            continue

        if is_too_old(job.get("posted_at")):
            continue

        score, resume_label, s_aiml, s_da = score_both_resumes(title, desc)
        if score < MIN_MATCH_SCORE:
            continue

        job["match_score"]    = score
        job["resume_version"] = resume_label
        job["score_aiml"]     = s_aiml
        job["score_da"]       = s_da
        job["h1b_confirmed"]  = has_h1b(desc)
        results.append(job)

    results.sort(key=lambda x: x["match_score"], reverse=True)
    print(f"[Matcher] {len(results)} jobs passed filter (>={MIN_MATCH_SCORE*100:.0f}% match).")
    return results
