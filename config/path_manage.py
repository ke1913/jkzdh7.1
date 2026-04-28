"""路径管理工具，负责根据项目根目录计算配置、数据和报告文件的实际路径。"""

import os


def root_path():
    """返回项目根目录的绝对路径。"""
    # 先定位到当前文件所在目录，再向上回退一级到项目根目录。
    root_path = os.path.dirname(os.path.dirname(os.path.realpath(__file__)).replace("\\", "/"))
    return root_path


def get_excel_file():
    """返回 Excel 测试用例文件路径。"""
    return root_path() + "/data/测试用例完整版.xlsx"


def get_report_path():
    """返回 Allure 汇总文件 summary.json 的路径。"""
    return root_path() + "/report/html_report/widgets/summary.json"


def get_msg_path():
    """返回消息通知配置文件 message.ini 的路径。"""
    return root_path() + "/config/message.ini"

