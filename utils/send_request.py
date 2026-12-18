import logging
import requests
import allure
import pymysql

from config.config import DB_CHARSET, DB_DATABASE, DB_PORT, DB_HOST, DB_PASSWORD, DB_USERNAME


@allure.step('2.请求http接口')
def send_http_request(**requests_data):
    res = requests.request(**requests_data)
    logging.info(f"2.发送HTTP请求, 响应文本为: {res.text}")
    return res

def send_jdbc_conn(sql, index=0):
    """
    连接mysql
    :param index: 索引
    :param sql: sql语句
    :return:
    """

    MYSQL_LOGIN = {
        'user': DB_USERNAME,
        'password': DB_PASSWORD,
        'host': DB_HOST,
        'port': DB_PORT,
        'database': DB_DATABASE,
        'charset': DB_CHARSET
    }

    conn = pymysql.Connect(**MYSQL_LOGIN)
    cur = conn.cursor()

    cur.execute(sql)

    row = cur.fetchone()
    if row is None:
        raise AssertionError(f"SQL 未返回任何行: {sql}")
    actual = row[index]

    cur.close()
    conn.close()

    return actual
