"""将测试用例数据转换为 HTTP 请求参数。"""

import logging

import allure

from utils.config_parser import GetConfig


# 初始化配置读取器，后续用于获取基础地址。
config = GetConfig()


@allure.step("1.解析请求数据")
def analyse_case(case):
    """把一行 Excel 用例解析为 requests 可直接使用的参数字典。"""
    # 读取请求方法。
    method = case["method"]

    # 拼接环境基础地址和接口路径。
    base_url = config.get_base_url()
    url = base_url + case["path"]

    # 依次解析请求头、查询参数、表单、JSON 和文件字段。
    hearders = eval(case["headers"]) if isinstance(case["headers"], str) else None
    params = eval(case["params"]) if isinstance(case["params"], str) else None
    data = eval(case["data"]) if isinstance(case["data"], str) else None

    json = eval(case["json"]) if isinstance(case["json"], str) else None
    files = eval(case["files"]) if isinstance(case["files"], str) else None

    # 把解析后的字段统一收口成请求字典。
    request_data = {
        "method": method,
        "url": url,
        "headers": hearders,
        "params": params,
        "data": data,
        "json": json,
        "files": files,
    }

    # 记录解析结果，便于调试请求前的数据状态。
    logging.info(f"1.解析请求数据, 请求数据为: {request_data}")
    allure.attach(f"{request_data}", name="解析数据结果")
    return request_data
