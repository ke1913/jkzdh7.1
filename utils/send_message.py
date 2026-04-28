"""测试结果通知模块，支持钉钉渠道消息发送。"""

import time

from dingtalkchatbot.chatbot import DingtalkChatbot

from utils.config_parser import GetConfig
from utils.get_test_result_data import get_test_result_data


class SendMessage:
    """消息发送基类，负责准备报告数据和公共配置。"""

    def __init__(self, report_link=None):
        # 初始化配置读取器。
        self.get_config = GetConfig()

        # 优先使用外部传入的报告链接，否则退回配置文件默认值。
        self.report_link = report_link or self.get_config.get_report_link()

        # 记录消息发送时间。
        self.now = time.strftime("%Y-%m-%d %H:%M:%S")

        # 读取钉钉 webhook 和签名密钥配置。
        self.config_dingding = self.get_config.get_message_dingding()

        # 从 Allure 报告中提取执行统计结果。
        self.result = get_test_result_data()
        self.passed = self.result.get("passed", 0)
        self.failed = self.result.get("failed", 0)
        self.skipped = self.result.get("skipped", 0)

    def send_message(self):
        """发送消息动作由子类实现。"""
        raise NotImplementedError("发送消息的子类必须实现的方法")


class SendDingDingMessage(SendMessage):
    """钉钉消息发送实现。"""

    def send_message(self):
        """发送 Markdown 格式的测试报告通知。"""
        # 基于 webhook 和 secret 初始化钉钉机器人。
        ding = DingtalkChatbot(self.config_dingding.get("webhook"), self.config_dingding.get("secret"))

        # 发送包含测试结果概览和报告链接的 Markdown 消息。
        ding.send_markdown("接口自动化测试报告", text=f"""
        **接口自动化测试概述**
- **测试时间**：{self.now}
- **测试结果**：
  - 成功：{self.passed}条
  - 失败：{self.failed}条
  - 跳过：{self.skipped}条
- **测试报告链接**：[点击访问]({self.report_link})
        """)
