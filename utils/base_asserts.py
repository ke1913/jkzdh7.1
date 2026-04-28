"""基础断言能力封装，提供状态码、业务码、字符串、类型和响应时间等通用判断。"""

import logging

import pytest

from utils.get_keywords import GetKeywords


class BaseAsserts:
    """封装项目中通用的基础断言能力。"""

    @staticmethod
    def assume_msg(bool_res, result, expected):
        """统一封装 `pytest.assume` 的断言失败提示信息。"""
        assert_msg = f"预期结果：{expected}，实际结果：{result}"
        pytest.assume(bool_res, assert_msg)

    @staticmethod
    def status_code_assert(status_code, result):
        """校验响应状态码是否等于预期值。"""
        res = GetKeywords.get_keyword(result, "status_code")
        return res == status_code

    @staticmethod
    def code_assert(code, result):
        """校验业务码是否等于预期值。"""
        res = GetKeywords.get_keyword(result, "code")
        return res == code

    @staticmethod
    def str_assert(check_name, result):
        """校验字符串是否存在于响应结果中。"""
        return check_name in str(result)

    @staticmethod
    def type_assert(excepted_type, check_name):
        """校验字段值类型是否符合预期。"""
        return isinstance(check_name, excepted_type)

    @staticmethod
    def time_assert(response_time, excepted_time):
        """校验接口响应时间是否小于等于预期阈值。"""
        return response_time <= excepted_time


class MainAsserts(BaseAsserts):
    """多重 HTTP 断言的主调度器。"""

    def __init__(self, case, result):
        # 保存当前用例和响应结果，供后续断言分发时使用。
        self.__case = case
        self.__result = result

    def main_assert(self):
        """遍历多重断言配置并按关键字分发到对应断言函数。"""
        for key, value in eval(self.__case["check"]).items():
            if key == "status_code":
                logging.info(f"3.HTTP多重响应断言内容(status_code): 预期结果({value}) in 实际结果({self.__result})")
                self.assume_msg(self.status_code_assert(value, self.__result), self.__result, value)

            if key == "code":
                logging.info(f"3.HTTP多重响应断言内容(code): 预期结果({value}) in 实际结果({self.__result})")
                self.assume_msg(self.code_assert(value, self.__result), self.__result, value)

            if key == "str":
                # `str` 支持配置多个期望字符串，所以逐个断言。
                for v in value:
                    logging.info(f"3.HTTP多重响应断言内容(str): 预期结果({v}) in 实际结果({self.__result})")
                    self.assume_msg(self.str_assert(v, self.__result), self.__result, v)

            if key == "time":
                # 先从响应中提取实际耗时，再和阈值比较。
                response_time = GetKeywords.get_keyword(self.__result, "response_time")
                logging.info(f"3.HTTP多重响应断言内容(time): 预期结果({value}) >= 实际结果({response_time})")
                self.assume_msg(self.time_assert(response_time, value), value, response_time)

            if key == "type":
                # 类型断言支持对多个字段、多个位置执行检查。
                for v in value:
                    check_name = v.get("check_name")
                    check_type = v.get("check_type")
                    index = v.get("index")

                    if index == "all":
                        # 当 index 为 all 时，对所有匹配结果逐个做类型断言。
                        res_list = GetKeywords.get_keywords(self.__result, check_name)
                        for res in res_list:
                            logging.info(f"3.HTTP多重响应断言内容(type): 预期结果({check_type}) in 实际结果({res})")
                            self.assume_msg(self.type_assert(check_type, res), res, check_type)

                    if isinstance(index, int):
                        # 当 index 为整数时，只检查指定位置的结果。
                        res = GetKeywords.get_keyword(self.__result, check_name, index)
                        logging.info(f"3.HTTP多重响应断言内容(type): 预期结果({check_type}) in 实际结果({res})")
                        self.assume_msg(self.type_assert(check_type, res), res, check_type)
