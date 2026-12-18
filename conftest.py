import logging
import pytest
import requests
import time

from config.config import BASE_URL


RESET_URL = f"{BASE_URL}/api/_admin/reset"


@pytest.fixture(scope="session", autouse=True)
def reset_test_data():
    """会话级数据夹具：开始前复位到种子数据，结束后再复位清理。"""
    # ---- setup：初始数据 ----
    resp = requests.post(RESET_URL, timeout=10)
    resp.raise_for_status()
    body = resp.json()
    assert body.get("code") == 0, f"测试数据初始化失败: {body}"
    logging.info(f"测试数据初始化完成: {body}")

    yield

    # ---- teardown：销毁/恢复数据 ----
    try:
        resp = requests.post(RESET_URL, timeout=10)
        logging.info(f"测试数据清理完成: {resp.text}")
    except Exception as e:
        # 清理失败只记录，不覆盖用例本身的失败信息
        logging.warning(f"测试数据清理失败: {e}")


@pytest.fixture(scope="session")
def all_data():
    """用例间共享的全局变量容器，替代 TestRunner 的类属性。"""
    data = {}
    yield data
    data.clear()


def pytest_configure(config):
    """日志文件名按运行日期命名：api_test_YYYYMMDD.log"""
    config.option.log_file = f"./logs/api_test_{time.strftime('%Y%m%d')}.log"
