"""Allure 报告辅助工具，用于动态设置用例在报告中的展示信息。"""

import allure


def allure_init(case):
    """根据用例数据初始化 Allure 报告标题、模块和场景。"""
    # 设置一级业务模块。
    allure.dynamic.feature(case["feature"])
    # 设置二级业务场景。
    allure.dynamic.story(case["story"])
    # 使用用例 ID 和标题组装最终展示名称。
    allure.dynamic.title(f"ID:{case['id']} -- {case['title']}")
