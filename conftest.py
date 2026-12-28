import logging
import subprocess

import pytest
import requests
import time
import os

from config.config import BASE_URL


# RESET_URL = f"{BASE_URL}/api/_admin/reset"

# 数据复位：URL 与 CMD 二选一，优先级 URL > CMD；都不设 = 不复位
RESET_URL = os.getenv("API_RESET_URL", "").strip()
RESET_METHOD = os.getenv("API_RESET_METHOD", "POST").upper()
RESET_CMD = os.getenv("API_RESET_CMD", "").strip()
RESET_ON_TEARDOWN = os.getenv("API_RESET_ON_TEARDOWN", "true").lower() == "true"
RESET_OK_TEXT = os.getenv("API_RESET_OK_TEXT", "")   # 可选：复位响应里必须包含的文字


def _do_reset():
    if RESET_URL:
        resp = requests.request(RESET_METHOD, RESET_URL, timeout=30)
        resp.raise_for_status()
        if RESET_OK_TEXT and RESET_OK_TEXT not in resp.text:
            raise AssertionError(f"复位响应未包含 {RESET_OK_TEXT!r}: {resp.text[:200]}")
        logging.info(f"测试数据复位完成(HTTP {RESET_METHOD} {RESET_URL}): {resp.text[:200]}")
    else:
        r = subprocess.run(RESET_CMD, shell=True, capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError(f"复位命令失败: {r.stderr[:500]}")
        logging.info(f"测试数据复位完成(CMD): {r.stdout[:200]}")


# @pytest.fixture(scope="session", autouse=True)
# def reset_test_data():
#     """会话级数据夹具：开始前复位到种子数据，结束后再复位清理。"""
#     # ---- setup：初始数据 ----
#     resp = requests.post(RESET_URL, timeout=10)
#     resp.raise_for_status()
#     body = resp.json()
#     assert body.get("code") == 0, f"测试数据初始化失败: {body}"
#     logging.info(f"测试数据初始化完成: {body}")
#
#     yield
#
#     # ---- teardown：销毁/恢复数据 ----
#     try:
#         resp = requests.post(RESET_URL, timeout=10)
#         logging.info(f"测试数据清理完成: {resp.text}")
#     except Exception as e:
#         # 清理失败只记录，不覆盖用例本身的失败信息
#         logging.warning(f"测试数据清理失败: {e}")


@pytest.fixture(scope="session")
def all_data():
    """用例间共享的全局变量容器，替代 TestRunner 的类属性。"""
    data = {}
    yield data
    data.clear()


def pytest_configure(config):
    """日志文件名按运行日期命名：api_test_YYYYMMDD.log"""
    config.option.log_file = f"./logs/api_test_{time.strftime('%Y%m%d')}.log"

@pytest.fixture(scope="session", autouse=True)
def reset_test_data():
    """会话级数据复位：未配置 API_RESET_URL / API_RESET_CMD 时直接跳过"""
    if not (RESET_URL or RESET_CMD):
        yield
        return
    _do_reset()
    yield
    if RESET_ON_TEARDOWN:
        try:
            _do_reset()
        except Exception as e:
            logging.warning(f"测试数据清理失败: {e}")