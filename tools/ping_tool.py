# tools/ping_tool.py - 真实 Ping 检测工具

import platform
import re
import subprocess

from langchain_core.tools import tool

from config import config
from security.audit import audit_tool_call, app_logger
from security.validator import InputValidator


@tool
def ping_tool(target: str) -> str:
    """
    检测本机到目标主机或IP的网络连通性（真实执行系统ping命令）。

    参数:
        target: 目标主机名或IP地址（例如: 192.168.1.1 或 www.baidu.com）
    返回:
        Ping结果，包含是否可达和平均延迟
    """
    return _ping_impl(target)


@audit_tool_call
def _ping_impl(target: str) -> str:
    """Ping 工具实现（带审计）"""
    # 输入验证
    try:
        target = InputValidator.validate_host(target)
    except ValueError as e:
        return f"❌ 输入验证失败: {str(e)}"

    app_logger.info(f"执行Ping: {target}")

    # 根据操作系统构造命令
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", "4", "-w", str(config.PING_TIMEOUT * 1000), target]
    else:
        cmd = ["ping", "-c", "4", "-W", str(config.PING_TIMEOUT), target]

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=config.PING_TIMEOUT + 5,
            encoding="utf-8",
            errors="replace",
        )

        if proc.returncode == 0:
            avg = _parse_avg_delay(proc.stdout, system)
            return (
                f"✅ Ping {target} 成功\n"
                f"平均延迟: {avg}\n"
                f"详细输出:\n{proc.stdout.strip()}"
            )
        else:
            output = proc.stderr.strip() or proc.stdout.strip()
            return f"❌ Ping {target} 失败（主机不可达）\n{output}"

    except subprocess.TimeoutExpired:
        return f"❌ Ping {target} 超时（>{config.PING_TIMEOUT}s）"
    except FileNotFoundError:
        return "❌ 未找到系统 ping 命令"
    except Exception as e:
        app_logger.error(f"Ping异常: {e}")
        return f"❌ Ping执行异常: {str(e)}"


def _parse_avg_delay(output: str, system: str) -> str:
    """从ping输出提取平均延迟"""
    try:
        if system == "windows":
            m = re.search(r'(?:平均|Average)\s*=\s*(\d+)\s*ms', output)
        else:
            m = re.search(r'rtt .+= [\d.]+/([\d.]+)/', output)
        if m:
            return f"{m.group(1)} ms"
    except Exception:
        pass
    return "未知"
