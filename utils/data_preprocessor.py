"""数据预处理模块，主要处理验证码获取、OCR 识别以及识别结果缓存。"""

import base64
from io import BytesIO

import ddddocr
import requests
from PIL import Image

from utils.config_parser import GetConfig
from utils.get_keywords import GetKeywords


# 初始化配置读取器，供验证码接口调用使用。
config = GetConfig()

# 用于缓存当前验证码接口返回的 sn 和 OCR 文本。
sn_text = {}

# 记录调用次数，配合重试场景控制验证码刷新时机。
run_nums = 0


def get_auth_captcha():
    """请求验证码接口，返回 sn 和图片数据。"""
    # 组装验证码接口请求参数。
    payload = {
        "method": "get",
        "url": config.get_base_url() + "/auth/captcha"
    }

    # 发起请求并直接把响应转成 JSON。
    response = requests.request(**payload).json()

    # 从响应里提取验证码唯一标识和 Base64 图片内容。
    sn = GetKeywords.get_keyword(response, "sn")
    image = GetKeywords.get_keyword(response, "image")

    return sn, image


def dddd_ocr_text():
    """调用 OCR 识别验证码，并返回 sn 与识别文本。"""
    # 先获取验证码图片和对应的 sn。
    sn, data = get_auth_captcha()

    # 过滤掉 `data:image/...;base64,` 这类头信息，只保留 Base64 正文。
    encode_data = data.split(",")[1]

    # 把 Base64 文本解码成图片二进制数据。
    decode_data = base64.b64decode(encode_data)

    # 把二进制数据加载成 Pillow 图像对象。
    image = Image.open(BytesIO(decode_data))

    # 再把图像写入内存字节流，供 ddddocr 识别。
    image_bytes = BytesIO()
    image.save(image_bytes, format="PNG")
    image_bytes = image_bytes.getvalue()

    # 初始化 OCR 引擎并识别文本。
    ocr = ddddocr.DdddOcr()
    text = ocr.classification(image_bytes)

    return sn, text


def get_res_sn_text():
    """获取验证码缓存，必要时重新请求并识别。"""
    global run_nums

    # 第一次调用或偶数次调用时刷新验证码，兼容失败重试场景。
    if not sn_text or run_nums % 2 == 0:
        sn, text = dddd_ocr_text()
        sn_text["sn"] = sn
        sn_text["text"] = text

    # 每调用一次就累加计数器。
    run_nums += 1

    return sn_text


if __name__ == "__main__":
    # 直接执行文件时输出 OCR 识别结果，便于本地调试。
    print(dddd_ocr_text())
