from utils.excel_utils import eval_value


class BaseCase:
    """
    统一解析用例中的断言/提取字段，供其他方法复用
    """

    def __init__(self, case):
        self.http_check = eval_value(case['check'])        # 需断言的字段
        self.http_expected = eval_value(case['expected'])  # 预期结果
        self.sql_check = eval_value(case['sql_check'])     # sql校验内容语句
        self.sql_expected = eval_value(case['sql_expected'])  # sql预期结果
        self.jsonExData = eval_value(case['jsonExData'])   # json提取
        self.sqlExData = eval_value(case['sqlExData'])     # sql提取
        self.headerExData = eval_value(case.get('headerExData', ''))    # 请求头cookie提取
