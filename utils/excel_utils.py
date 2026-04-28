"""Excel 用例读取工具，负责把测试表格转换为按场景排序的字典列表。"""

import openpyxl

from config.config import *
from utils.decorator import group_sort_decorator


@group_sort_decorator
def read_excel(file_path=EXCEL_FILE, sheet_name=SHEET_NAME):
    """读取 Excel 测试用例，并返回字典列表。"""
    # 打开 Excel 工作簿。
    workbook = openpyxl.load_workbook(file_path)

    # 选择指定工作表。
    worksheet = workbook[sheet_name]

    # 用于保存每一行转换后的用例字典。
    data = []

    # 第二行作为字段名行，读取每一列的 key。
    keys = [cell.value for cell in worksheet[2]]

    # 从第三行开始读取数据行，并只保留单元格值本身。
    for row in worksheet.iter_rows(min_row=3, values_only=True):
        dict_data = dict(zip(keys, row))
        # 保留全部读取结果，是否跳过由 pytest 收集阶段统一处理。
        data.append(dict_data)

    # 读取完成后关闭工作簿，释放文件句柄。
    workbook.close()

    return data


if __name__ == "__main__":
    # 本地直接运行时输出读取结果，便于检查表格解析效果。
    print(read_excel())
    print("=" * 100)
