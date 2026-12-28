import logging
import pytest

from utils.Template import Template
from utils.allure_utils import allure_init
from utils.analysis_data import analysis_data
from utils.assert_utils import Assert
from utils.excel_utils import read_excel
from utils.extract_utils import Extract
from utils.send_request import send_http_request


class TestRunner:

    data_list = read_excel()

    @pytest.mark.parametrize('case', data_list)
    def test_login(self, case, all_data):

        # 模板渲染，动态传参如{{token}}
        case = Template(all_data,case).template_render()

        # 初始化allure报告
        allure_init(case)

        # 测试用例描述信息
        logging.info(f"0.用例ID:{case['id']} 所属模块:{case['feature']} 场景:{case['story']} 标题:{case['title']}")


        # 解析请求的数据
        requests_data = analysis_data(case)

        # 请求接口
        res = send_http_request(**requests_data)

        # 创建assert类对象
        assert_utils = Assert(case)

        # HTTP断言逻辑：
        assert_utils.http_assert(res)

        # 数据库断言
        assert_utils.jdbc_assert()

        # 创建Extract类对象
        extract_data = Extract(case, all_data)
        # JSON提取
        extract_data.json_extract(res)
        # 请求头提取
        extract_data.header_extract(res)
        # 数据库提取
        extract_data.jdbc_extract()