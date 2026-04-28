"""测试结果汇总工具，用于从 Allure 报告中提取通过、失败等统计数据。"""

import json

from config.path_manage import get_report_path


def get_test_result_data():
    """读取 Allure `summary.json` 并返回统计字段。"""
    # 获取报告汇总文件路径。
    summary_path = get_report_path()

    # 打开汇总文件并解析为字典。
    with open(summary_path, "r", encoding="utf-8") as fq:
        summary = json.load(fq)

    # 只返回 statistic 节点，供消息通知直接使用。
    return summary.get("statistic")
