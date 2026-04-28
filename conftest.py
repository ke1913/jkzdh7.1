"""Pytest 全局配置模块，负责用例筛选和会话结束后的数据清理。"""

import logging

import pytest

from config.config import *
from utils.database import Database


def pytest_sessionfinish(session):
    """测试会话结束时执行一次收尾清理 SQL。"""
    logging.info("开始执行最后的清理数据的工作！！！")

    # 通过标记位避免 teardown 逻辑在同一轮会话中被重复执行。
    if not hasattr(session.config, "teardown_executed"):
        with Database() as db:
            # 执行预置清理 SQL，保证测试数据恢复到初始状态。
            db.execute_sql(SQL1, SQL2)
        session.config.teardown_executed = True


def pytest_collection_modifyitems(items):
    """在用例收集后根据 Excel 字段为用例打跳过或重试标记。"""
    # items 是 pytest 收集到的全部测试用例对象。
    for item in items:
        # 从参数化用例里读取当前行 Excel 用例数据。
        case = item.callspec.params.get("case", {})

        # 标记为不执行的用例在收集阶段直接跳过。
        if not case.get("is_true"):
            item.add_marker(pytest.mark.skip(reason="标记为跳过的测试用例"))

        # 如果配置了失败重跑次数，则为用例补上 flaky 标记。
        if case.get("reruns") > 0:
            item.add_marker(pytest.mark.flaky(reruns=case.get("reruns")))
