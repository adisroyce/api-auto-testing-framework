import logging
import json
import allure

from config.config import BASE_URL
from utils.excel_utils import eval_value



@allure.step('1.解析请求数据')
def analysis_data(case):
    """
    解析请求数据
    :param case:用例数据
    :return:请求数据
    """
    method = case['method']
    url = BASE_URL + case['path']
    params = eval_value(case['params'])
    data = eval_value(case['data'])
    json_data = eval_value(case['json'])
    files_data = eval_value(case['files'])
    headers = eval_value(case['headers'])


    # headers = eval(case['headers']) if isinstance(case['headers'], str) else None  # 这样写也行，排除None的情况

    requests_data = {
        'method': method,
        'url': url,
        'params': params,
        'json': json_data,
        'files': files_data,
        'headers': headers,
        'data': data,
    }

    logging.info(f"1.解析请求数据, 请求数据为: {requests_data}")

    allure.attach(
        body=json.dumps(requests_data, ensure_ascii=False, indent=2, default=str),
        name='解析数据结果',
        attachment_type=allure.attachment_type.TEXT,
    )


    return requests_data
