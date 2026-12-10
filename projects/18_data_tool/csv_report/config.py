import os

from dotenv import load_dotenv

# Reads .env and adds its values to the program's environment variables
load_dotenv()

API_KEY = os.environ["ANTHROPIC_API_KEY"]
MODEL_ID = os.environ["MODEL_ID"]
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
