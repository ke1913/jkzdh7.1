"""项目测试运行入口，负责启动 pytest、生成 Allure 报告，并发送测试结果通知。"""

import logging
import os

import pytest

from utils.report_server import ensure_report_server, get_report_url
from utils.send_message import SendDingDingMessage


if __name__ == "__main__":
    # 调用 pytest 执行参数化测试，并把 Allure 原始结果输出到指定目录。
    pytest.main([
        "-vs",
        "--setup-show",
        "./testcases/test_runner.py",
        "--alluredir",
        "./report/json_report",
        "--clean-alluredir",
    ])

    # 根据 Allure 原始结果生成可视化 HTML 报告。
    os.system("allure generate ./report/json_report -o ./report/html_report --clean")

    # 启动本地静态服务，方便通过局域网链接访问报告。
    ensure_report_server(os.path.abspath("./report/html_report"))

    # 发送包含报告地址的钉钉通知。
    SendDingDingMessage(report_link=get_report_url()).send_message()
