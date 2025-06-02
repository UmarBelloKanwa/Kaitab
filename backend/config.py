import os
from dotenv import load_dotenv

load_dotenv(".env")

ENV = os.getenv('APP_ENV', 'development')
load_dotenv(f'.env.{ENV}')

# Exported config variables
DATABASE_URL = os.getenv("DATABASE_URL")