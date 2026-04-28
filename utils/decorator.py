"""通用装饰器集合，提供单例、用例排序和请求包装等复用能力。"""

from collections import defaultdict
from operator import itemgetter

from utils.http_requester import HttpRequester


def singleton(cls):
    """为类提供单例能力，只保留一个实例。"""
    # 使用闭包字典保存不同类对应的唯一实例。
    instance = {}

    def get_instance(*args, **kwargs):
        # 第一次调用时创建实例，后续直接复用。
        if cls not in instance:
            instance[cls] = cls(*args, **kwargs)
        return instance[cls]

    return get_instance


def group_sort_decorator(func):
    """为读取出来的测试用例按场景分组并按顺序字段排序。"""

    def wrapper():
        # 调用被装饰函数，先得到原始 Excel 用例列表。
        data = func()
        grouped_data = defaultdict(list)

        # 先按 story 分组，保证同一场景的接口放在一起。
        for story in data:
            grouped_data[story["story"]].append(story)

        # 再对每个场景里的接口按照 order 字段排序。
        sorted_grouped_data = {
            story: sorted(item, key=itemgetter("order"))
            for story, item in grouped_data.items()
        }

        # 把分组排序后的数据重新摊平成列表，保持原有返回结构。
        res_data = []
        for value in sorted_grouped_data.values():
            res_data.extend(value)

        return res_data

    return wrapper


def http_request_wrapper(func):
    """把请求参数字典包装成真正的 HTTP 调用。"""

    def wrapper(*args, **kwargs):
        # 先获取业务函数构造的请求字典。
        data = func(*args, **kwargs)
        # 再统一交给 HttpRequester 执行请求。
        return HttpRequester().send_request(**data)

    return wrapper
