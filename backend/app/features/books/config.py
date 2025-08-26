import os
from dotenv import load_dotenv

load_dotenv(".env")

PDF_SERVICES_CLIENT_ID = os.getenv("PDF_SERVICES_CLIENT_ID")
PDF_SERVICES_CLIENT_SECRET = os.getenv("PDF_SERVICES_CLIENT_SECRET")
GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")
FRONTEND_URL = os.getenv("FRONTEND_URL")
