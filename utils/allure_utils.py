import allure


def allure_init(case):
    """
    初始化allure测试报告
    :param case: 用例
    :return:
    """
    allure.dynamic.feature(case["feature"])  # 赋予用例所属模块名
    allure.dynamic.story(case["story"])  # 赋予用例名称
    allure.dynamic.title(f"ID:{case['id']} - {case['title']}")  # 赋予用例标题