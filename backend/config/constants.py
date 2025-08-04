import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "your-project-id")
LOCATION = os.getenv("VERTEX_AI_LOCATION", "us-central1")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.0-flash-001")
BIGQUERY_DATASET = os.getenv("BIGQUERY_DATASET", "kyc_dataset")
BIGQUERY_TABLE = os.getenv("BIGQUERY_TABLE", "customer_profiles")
TABLE_NAME = f"{PROJECT_ID}.{BIGQUERY_DATASET}.{BIGQUERY_TABLE}"

TEMPERATURE = 0.27
MAX_OUTPUT_TOKENS = 8192
