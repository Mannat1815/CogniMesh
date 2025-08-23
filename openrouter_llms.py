# openrouter_llms.py
import os
import logging
from langchain_community.chat_models import ChatOpenAI
from dotenv import load_dotenv

# Load environment variables from .env (for local dev)
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get API key from environment or Streamlit secrets
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = "https://openrouter.ai/api/v1"

if not API_KEY:
    logger.warning("⚠️ OPENROUTER_API_KEY not found. Please set it in Streamlit secrets or .env")

# Configure OpenRouter API with free models
llm_configs = {
    "gap_finder": ChatOpenAI(
        model_name="tencent/hunyuan-a13b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "advisor": ChatOpenAI(
        model_name="mistralai/mistral-small-3.2-24b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "resource_allocator": ChatOpenAI(
        model_name="google/gemma-2-9b-it:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "timeline": ChatOpenAI(
        model_name="tencent/hunyuan-a13b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "scheduler": ChatOpenAI(
        model_name="mistralai/mistral-small-3.2-24b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "pinger": ChatOpenAI(
        model_name="google/gemma-2-9b-it:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "risk": ChatOpenAI(
        model_name="tencent/hunyuan-a13b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "tracker": ChatOpenAI(
        model_name="mistralai/mistral-small-3.2-24b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "test": ChatOpenAI(
        model_name="google/gemma-2-9b-it:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "feedback": ChatOpenAI(
        model_name="tencent/hunyuan-a13b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "eval": ChatOpenAI(
        model_name="mistralai/mistral-small-3.2-24b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "doc": ChatOpenAI(
        model_name="google/gemma-2-9b-it:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
    "draft": ChatOpenAI(
        model_name="tencent/hunyuan-a13b-instruct:free",
        openai_api_key=API_KEY,
        openai_api_base=BASE_URL,
    ),
}

logger.info("✅ Initialized llm_configs with free models")

