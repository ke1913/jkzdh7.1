"""项目全局配置模块，统一暴露测试数据、报告、通知和加解密相关常量。"""

import config

from config.path_manage import (
    get_excel_file,
    get_msg_path,
    get_report_path,
)

# Excel 测试用例文件路径。
EXCEL_FILE = get_excel_file()

# 默认读取的工作表名称。
SHEET_NAME = "Sheet1"

# 测试结束后用于清理数据库脏数据的 SQL。
SQL1 = 'DELETE from base_data_store_center where code = "bm_ck_04" or code = "bm_ck_05"'
SQL2 = """DELETE from op_logs where extra = '{"code":"bm_ck_04","name":"北梦测试仓库4"}' or extra = '{"code":"bm_ck_05","name":"北梦测试仓库5"}'"""

# Allure 汇总结果文件路径。
report_path = get_report_path()

# 接口基础地址。
BASE_URL = "https://adassetserver-cn-new-dev.changdu.ltd"

# 数据库连接配置。
DATABASE_CONFIG = {
    "host": "1.95.210.32",
    "port": 3306,
    "database": "xingyun",
    "user": "root",
    "password": "xiaobeiup2025",
    "charset": "utf8",
}

# 消息通知配置文件路径。
message_ini_path = get_msg_path()

# RSA 私钥字符串，用于解密接口返回的加密数据。
priKey_str = "MIIEvAIBADANBgkqhkiG9w0BAQEFAASCBKYwggSiAgEAAoIBAQCCdohWKOA7Bhx9+c3uOP9OyTxMFYqOSwKvIdgkZf7vRZmm4KEX3rOUZhSKWyyTrDdOU2BA0mXa+ny86ZhIGi+9mG1ortlk3F3yFKPuMMN8yPob8gz63JSzZyaUKmjToT2PAQNC1DK7504vL7g3Gg1sTdsNvdnO/F60aBbvL5muHgujzSgGCsxggUefjay30dPW6hNEnqUTMAElWUgG9O8lStNsp2FMor+uCdxyfdxIchofHiXhQ3yC9NpQrhY9WZ/eQcUdaKKang9V/cmC6JYpWX7HX+kI1J0MCeMR1iDMtVGHt3EETXSFLdXYRHkMkgYb33v+63n5AzcXdr9MZ69JAgMBAAECggEAKDSpXYwpVmdSvowOp7zPCZPAzl3RHnsFb72JY+Y/A7Q6XxBY9Qc/5pry95STj0sCnFPblP6CP1L0wC9pK8dOMSrZhOplusyi8yjjQFOs2zcAxT36PBFgjk1auUy8k4PcecbBH4ZPwFLPaIFXTzvrKRZxTLHWfxCNiyGM99d+kAbnrDxSzASy8qbQdZd4LOMnj5MjPBGTsSFP9kztYBl0Uu0ecdR4pS5MfBDccsdOFAcr+DBOmnf86TGDgL1FzaCF8IB3uh5Pw7mFOLhUfEPazLa+UYzu8+tlTF+IFuVa6bcmP01Zd9rXCxo8lLJkc4JELVkzR82bn4TIKoy0bonVFQKBgQC91Cd7qDzlE2l/kvbJK9rJxDRUf46FKaPl5ZztG9mkeAm16sFujceRp3gnS/QHbq2XQFGq0VklhUZ2jb1nI0Mhlj8ID06xuJCLafpdF6aWrBO/OCah9i/Vq1MpxsRMw+LU1J7H16PTrhzn3bNNcM6evTzafJhz8l0TpqHsfp1xIwKBgQCv8Lq2sT0QpJ4pdxl/HfQEWOviF8IPutbdAZdFkrZXaRTwCtQ1rLs+HlSoVy0TlqMJQqZrfLyaYeXy35a/NppSAbWLPzrPIO471dZpVNTGgeEbcBphxMAdyYbYCakFFh4exWEGs6lmw2dG2FgxlGcRvcHq+WVlqIsk9SLdVXYiowKBgH8snO8JPRKzOKCRUuhfiwpVekGJ2293ACjK9aEcYWkASnEnv0NTlPoN2j9pcSlxirakDpKEAldSvGw8dUGdrCHaSIwbxTrnTV85NtQbPi3/RpN7CNbE2jMpvmNkmKpdKaAwedekrkrogNEOBEvDYYmTeiteAbzcCGNb5WtNQClFAoGAQzpG/hwHa16bmNiLg4kcfrTDnWbankwUYeqDtO/0gL4EZByfLctM2NWaH6D/9mYu8hDnqlbFcnBJ/130KihhG0jP599HR3Ib1f1FqoXhr+Bc9bEGQ6l8h2VEAzTdwrXK2JMvGfJ4nm23/tgYCwnbwGmzuWeGmSunz31jzxMiyuUCgYAcTQ9V3WZilNF7VYAXCghxI65Bstpv9vPlcXdR6IZSe5vUT9PMdgwx1zjcUdwiYBCW52u6fd9WNL32fF4ouJbNEWu2xFoxLXlNj9SF0kvBGruLFD+qzQeGJx46++tctsII6QIRJf3JFyrovLJtJ63b0eTg0DU9Uuc6DsoOjqh5Fg=="
