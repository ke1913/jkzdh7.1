"""关键字提取工具，基于 jsonpath 从响应数据中提取单值或多值字段。"""

import logging

import jsonpath


class GetKeywords(object):
    """对 jsonpath 做二次封装，统一提取响应字段。"""

    @staticmethod
    def get_keyword(data, name, index=0):
        """提取单个关键字结果。"""
        try:
            # 使用 jsonpath 递归查找目标字段，并按索引返回指定值。
            result = jsonpath.jsonpath(data, f"$..{name}")[index]
        except Exception:
            result = False

        # 提取失败时记录错误日志，成功时返回结果。
        if result is False:
            logging.error(f"jsonpath提取失败: 原本提取的元数据是{data}，提取的值是{name}")
        else:
            return result

    @staticmethod
    def get_keywords(data, name):
        """提取同名关键字的全部结果列表。"""
        try:
            # 返回所有匹配项，适合批量类型断言等场景。
            result = jsonpath.jsonpath(data, f"$..{name}")
        except Exception:
            result = False

        # 提取失败时输出日志，成功时返回列表。
        if result is False:
            logging.error(f"jsonpath提取失败: 原本提取的元数据是{data}，提取的值是{name}")
        else:
            return result
