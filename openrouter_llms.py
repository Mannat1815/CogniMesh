# openrouter_llms.py
from langchain_community.chat_models import ChatOpenAI
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Hardcoded API key
API_KEY = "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"
BASE_URL = "https://openrouter.ai/api/v1"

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


logger.info("Initialized llm_configs with free models")
