"""正则提取工具，封装从文本响应中按表达式抓取指定分组内容的能力。"""

import re


def re_match_value(string, pattern, index=0):
    """使用正则表达式提取指定分组结果。"""
    # 把所有匹配到的第一个分组收集成列表。
    matches = [match.group(1) for match in re.finditer(pattern, string)]

    # 返回指定位置的匹配结果。
    return matches[index]
