"""配置解析器，负责读取数据库、基础地址和消息通知配置并转换成结构化数据。"""

import configparser

from config.config import BASE_URL, DATABASE_CONFIG, message_ini_path
from utils.decorator import singleton


@singleton
class GetConfig:
    """配置读取器，使用单例模式避免重复初始化配置对象。"""

    def __init__(self):
        # 创建 ConfigParser 实例，用于读取 ini 配置文件。
        self.cfg = configparser.ConfigParser()

    def get_database_data(self, database="database"):
        """返回数据库连接配置字典。"""
        return DATABASE_CONFIG.copy()

    def get_base_url(self):
        """返回接口基础地址。"""
        return BASE_URL

    def get_message_dingding(self):
        """读取钉钉消息通知相关配置。"""
        self.cfg.read(message_ini_path, encoding="utf-8")
        data = dict(self.cfg.items("dingding"))
        return data

    def get_message_report_path(self):
        """读取测试报告链接相关配置。"""
        self.cfg.read(message_ini_path, encoding="utf-8")
        data = dict(self.cfg.items("report"))
        return data

    def get_report_link(self):
        """返回配置文件中的报告访问链接。"""
        report_config = self.get_message_report_path()
        return report_config.get("report_link")


if __name__ == "__main__":
    # 简单验证配置读取能力是否正常。
    c1 = GetConfig()
    print(c1.get_database_data())
    print(c1.get_base_url())
