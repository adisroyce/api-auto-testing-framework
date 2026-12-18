import os

import openpyxl

from config.config import EXCEL_FILE, SHEET_NAME


def get_root_path(*filepath):
    """获取项目根目录，或拼接项目内路径"""
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(str(__file__))))
    if filepath:
        return os.path.join(project_dir, *filepath)
    return project_dir


def read_excel(filepath=EXCEL_FILE, sheet=SHEET_NAME, keys_row=2, values_row=3):
    """
    获取excel的接口数据
    :param values_row: 数据开始行号
    :param keys_row: 表头行号
    :param sheet: 选择对应的sheet
    :param filepath: excel数据文件路径
    :return: 所有接口数据
    """

    data = []  # 初始化空列表，用于组装字典

    wb = openpyxl.load_workbook(filepath)  # 打开已有文件
    # worksheet = wb.active   # 默认打开活跃的那张表
    worksheet = wb[sheet]    # 选择表
    keys = [cell.value for cell in worksheet[keys_row]]
    for row in worksheet.iter_rows(min_row=values_row, values_only=True):    # values_only为只返回值
        keys_values = dict(zip(keys, row))

        # is_True为True时，执行用例
        if keys_values['is_true'] is True:
            data.append(keys_values)

    wb.close()
    return data

def eval_value(value):
    """
    解析 Excel 单元格的值：
    - None / 空字符串 / 纯空白 → 原样返回
    - 非字符串类型（int/float/bool/datetime）→ 原样返回
    - 字符串 → 尝试 eval，失败则返回原字符串
    """
    # 1. 空值判断
    if value is None:
        return value
    if isinstance(value, str) and not value.strip():
        return value

    # 2. 非字符串直接返回（Excel 里的数字、日期本身就是正确类型）
    if not isinstance(value, str):
        return value

    # 3. 字符串尝试 eval
    try:
        return eval(value.strip())
    except Exception:
        return value
