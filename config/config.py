import os

# 环境地址
BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:18080")

# 读取用例数据路径
EXCEL_FILE = os.getenv("API_EXCEL_FILE", "./data/api_test_cases.xlsx")
SHEET_NAME = os.getenv("API_SHEET_NAME", "TestCases")

# JDBC连接信息
DB_HOST = os.getenv("API_DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("API_DB_PORT", "3306"))
DB_USERNAME = os.getenv("API_DB_USERNAME", "root")
DB_PASSWORD = os.getenv("API_DB_PASSWORD", "Aa123456.")
DB_DATABASE = os.getenv("API_DB_DATABASE", "api_testing")
DB_CHARSET = os.getenv("API_DB_CHARSET", "utf8")
