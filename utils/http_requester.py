"""HTTP 请求发送器，统一处理响应解析和解密。"""

import logging

import allure
import requests

from config.config import priKey_str
from utils.crypto_utils import crypto_decrypt


class HttpRequester(object):
    """统一封装 HTTP 请求发送和响应整理逻辑。"""

    def __init__(self, timeout=3):
        # 保存默认超时时间。
        self.__timeout = timeout

    @allure.step("2.发送HTTP请求")
    def send_request(self, **request_data):
        """对外暴露的发送请求入口。"""
        return self.__send_request(**request_data)

    def __send_request(self, **request_data):
        """执行真实 HTTP 请求并整理标准响应结构。"""
        # 校验必填参数是否齐全。
        requited_field = ["method", "url"]
        if not all(field in request_data for field in requited_field):
            raise ValueError(f"http请求缺少必传的参数：{requited_field}")

        # 如果外部没有传 timeout，则使用默认超时时间。
        request_data.setdefault("timeout", self.__timeout)

        try:
            # 使用 Session 发起请求，便于复用底层连接。
            with requests.Session() as session:
                res = session.request(**request_data)

        except requests.RequestException as e:
            # 网络层异常单独记录，便于定位连接、超时等问题。
            logging.error(f"HTTP请求失败，异常是：{e}")
            logging.error(f"HTTP请求失败，参数是：{request_data}")
            return {"error": str(e)}
        except Exception as e:
            # 兜底处理其他未知异常。
            logging.error(f"发送未知错误：{e}")
            return {"error": str(e)}

        else:
            # 请求成功后，优先尝试按 JSON 解析响应。
            try:
                data = res.json()

                # 获取 data 字段，某些接口会把真实内容加密后放在这里。
                data_data = data.get("data")

                # 如果 data 字段是字符串，则按加密内容解密。
                if isinstance(data_data, str):
                    data = crypto_decrypt(priKey_str, data_data)

            except ValueError:
                # 不是 JSON 响应时，退回文本格式。
                data = res.text

            # 统一组装框架内部使用的响应结构。
            response = {
                "status_code": res.status_code,
                "json_data": data,
                "response_time": res.elapsed.total_seconds() * 1000
            }

            logging.info(f"2.发送HTTP请求, 响应内容为: {response}")
            return response


if __name__ == "__main__":
    # 保留原有调试入口。
    hr = HttpRequester()
    hr.send_request(method="get", url2="www.baidu.com")
