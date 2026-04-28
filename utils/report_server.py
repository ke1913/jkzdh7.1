"""启动本地 HTTP 服务，用于提供测试报告访问链接。"""

import os
import socket
import subprocess
import sys
import time


# 约定本地报告服务默认监听的端口。
REPORT_SERVER_PORT = 18080


def _is_port_open(host, port):
    """检查指定主机端口是否已经被占用。"""
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def _get_local_ip():
    """获取当前机器在局域网中的可访问 IP。"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 通过向外建立 UDP 连接，让系统自动选出本机出口 IP。
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        # 获取失败时回退到本地回环地址。
        return "127.0.0.1"
    finally:
        sock.close()


def ensure_report_server(report_dir, port=REPORT_SERVER_PORT):
    """按需启动后台报告服务。"""
    # 如果端口已经开放，说明服务已启动，直接返回。
    if _is_port_open("127.0.0.1", port):
        return

    # 组装启动 Python 静态文件服务的命令。
    command = [
        sys.executable,
        "-m",
        "http.server",
        str(port),
        "--bind",
        "0.0.0.0",
        "--directory",
        report_dir,
    ]

    # Windows 下通过无窗口方式启动后台进程。
    creationflags = 0
    if os.name == "nt":
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW

    subprocess.Popen(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
        close_fds=True,
    )

    # 轮询端口状态，等待服务真正启动完成。
    for _ in range(10):
        if _is_port_open("127.0.0.1", port):
            return
        time.sleep(0.2)


def get_report_url(port=REPORT_SERVER_PORT):
    """返回可用于钉钉访问的测试报告链接。"""
    return f"http://{_get_local_ip()}:{port}/index.html"
