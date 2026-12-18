import json
import logging

import jsonpath
import allure

from utils.excel_utils import eval_value
from utils.send_request import send_jdbc_conn
from utils.base_case import BaseCase


class Extract(BaseCase):
    def __init__(self, case, all_data):
        super().__init__(case)
        self.all_data = all_data

    def json_extract(self, res):
        """
        json提取
        :param res: 要提取的数据源
        :return: 提取到self.all_data中
        """
        if self.jsonExData:
            with allure.step('4.JSON数据提取'):
                for key, value in self.jsonExData.items():
                    value = jsonpath.jsonpath(res.json(), value)[0]
                    self.all_data[key] = value

                    allure.attach(body=json.dumps({key:value}, ensure_ascii=False, indent=2, default=str),
                                  name='JSON提取内容',
                                  attachment_type=allure.attachment_type.TEXT)

                logging.info(f"4.JSON提取, 根据{self.jsonExData}提取数据, 此时全局变量为: {self.all_data}")


    def jdbc_extract(self):
        """
       JDBC提取
       :return: 提取到self.all_data中
       """
        if self.sqlExData:
            with allure.step('4.JDBC数据提取'):
                for key, value in self.sqlExData.items():
                    actual = send_jdbc_conn(value)

                    self.all_data[key] = actual

                    allure.attach(body=json.dumps({key: actual}, ensure_ascii=False, indent=2, default=str),
                                  name='JSON提取内容',
                                  attachment_type=allure.attachment_type.TEXT)

                logging.info(f"4.JDBC提取, 根据{self.sqlExData}提取数据, 此时全局变量为: {self.all_data}")