import os

import pytest
import time



if __name__ == '__main__':
    # 格式: '20261217'
    now_time = time.strftime("%Y%m%d")

    # --alluredir ./report/json_report 指定一个目录, 并生成中间结果
    # --clean-alluredir 每次运行会清空中间结果
    pytest.main(['-vs','./testcases/test_runner.py','--alluredir',f'./reports/{now_time}/json_report','--clean-alluredir'])

    # os.system(命令) 相当于在 cmd 中执行命令
    # allure generate 中间结果目录 -o 目标html报告目录 --clean
    os.system(f"allure generate ./reports/{now_time}/json_report -o ./reports/{now_time}/html_report --clean")