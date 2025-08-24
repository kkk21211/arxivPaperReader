import os
from dotenv import load_dotenv

load_dotenv()

ARXIV_API_URL = "http://export.arxiv.org/api/query"

OUTPUT_DIR = "output"
PAPER_SUMMARIES_DIR = os.path.join(OUTPUT_DIR, "summaries")
RECOMMENDATIONS_DIR = os.path.join(OUTPUT_DIR, "recommendations")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(PAPER_SUMMARIES_DIR, exist_ok=True)
os.makedirs(RECOMMENDATIONS_DIR, exist_ok=True)

# 从环境变量读取参数，支持动态配置
MAX_RESULTS = int(os.getenv('MAX_RESULTS', 1))
DAYS_BACK = int(os.getenv('DAYS_BACK', 30))
# QUERY 将在运行时动态设置，不在这里设置默认值

# AI摘要配置
SKIP_AI_SUMMARY = False 