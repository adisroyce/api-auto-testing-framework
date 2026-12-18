import logging
import jsonpath
import allure
from utils.send_request import send_jdbc_conn
from utils.base_case import BaseCase


class Assert(BaseCase):

    @allure.step('3.http响应断言')
    def http_assert(self, res, index=0):
        # HTTP断言逻辑：
        # 如果用例中需要校验的是响应码，则先校验响应码
        # 如果有明确的校验字段，用jsonpath匹配预期结果expected值是否一致；
        # 如果没有明确的校验字段，则直接用预期结果是否包含实际输出结果的文本

        if self.http_check == "status_code":
            logging.info(f"3.HTTP响应码断言: 实际结果({res.status_code}) == 预期结果({self.http_expected})")
            allure.attach(f"实际结果({res.status_code}) == 预期结果({self.http_expected})",
                          name='HTTP断言结果',
                          attachment_type=allure.attachment_type.TEXT)
            assert res.status_code == self.http_expected

        elif self.http_check:
            result = jsonpath.jsonpath(res.json(), self.http_check)[index]
            logging.info(f"3.HTTP响应内容断言: 实际结果({result}) == 预期结果({self.http_expected})")
            allure.attach(f"实际结果({result}) == 预期结果({self.http_expected})",
                          name='HTTP断言结果',
                          attachment_type=allure.attachment_type.TEXT)
            assert result == self.http_expected

        else:
            logging.info(f"3.HTTP响应内容断言: 预期结果({self.http_expected} in 实际结果({res.text}))")
            allure.attach(f"预期结果({self.http_expected}) in 实际结果({res.text})",
                          name='HTTP断言结果',
                          attachment_type=allure.attachment_type.TEXT)
            assert self.http_expected in res.text

    # @allure.step('3.mysql响应断言')
    def jdbc_assert(self):
        # 数据库断言
        if self.sql_check and self.sql_expected:
            # 在此标记步骤原因：当真的用到了mysql响应断言，那就显示该步骤，如果没用到，就不显示；放外面就所有步骤都显示
            with allure.step('3.JDBC响应断言'):
                actual = send_jdbc_conn(self.sql_check)
                logging.info(f"3.JDBC响应内容断言: 实际结果({actual} == 预期结果({self.sql_expected}))")
                allure.attach(f"实际结果({actual}) == 预期结果({self.sql_expected})",
                              name='JDBC断言结果',
                              attachment_type=allure.attachment_type.TEXT)
                assert actual == self.sql_expected