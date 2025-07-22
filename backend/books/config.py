import os
from dotenv import load_dotenv

load_dotenv(".env")
load_dotenv(".env.backend")

ENV = os.getenv("APP_ENV", "development")
load_dotenv(f".env.{ENV}")

PDF_SERVICES_CLIENT_ID = os.getenv("PDF_SERVICES_CLIENT_ID")
PDF_SERVICES_CLIENT_SECRET = os.getenv("PDF_SERVICES_CLIENT_SECRET")