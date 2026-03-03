# tools/bandwidth_tool.py - 实时带宽监控工具

import time
from typing import Optional

import psutil
from langchain_core.tools import tool

from security.audit import audit_tool_call, app_logger
from security.validator import InputValidator


@tool
def bandwidth_monitor_tool(
    interface_name: Optional[str] = None,
    duration: int = 3
) -> str:
    """
    实时监控网络接口的带宽速率（上传/下载 KB/s 或 MB/s）。

    参数:
        interface_name: (可选) 接口名称，不填则统计所有接口总量
        duration      : 采样时长（秒，1-10，默认3）
    返回:
        实时带宽速率和累计流量信息
    """
    return _bandwidth_impl(interface_name, duration)


@audit_tool_call
def _bandwidth_impl(interface_name: Optional[str], duration: int) -> str:
    """带宽监控实现"""
    duration = max(1, min(int(duration), 10))

    if interface_name:
        try:
            interface_name = InputValidator.validate_interface(interface_name)
        except ValueError as e:
            return f"❌ 输入验证失败: {str(e)}"

    app_logger.info(f"带宽监控: 接口={interface_name or '全部'}, 时长={duration}s")

    try:
        # 采样前
        before = _get_counters(interface_name)
        if before is None:
            available = ", ".join(psutil.net_io_counters(pernic=True).keys())
            return f"❌ 未找到接口 '{interface_name}'，可用: {available}"

        time.sleep(duration)

        # 采样后
        after = _get_counters(interface_name)

        sent_rate  = (after.bytes_sent - before.bytes_sent) / duration
        recv_rate  = (after.bytes_recv - before.bytes_recv) / duration
        total_sent = after.bytes_sent
        total_recv = after.bytes_recv

        label = f"接口 [{interface_name}]" if interface_name else "所有接口合计"
        return (
            f"📊 带宽监控结果 - {label}\n"
            f"采样时长  : {duration} 秒\n"
            f"上传速率  : {_hr(sent_rate)}/s\n"
            f"下载速率  : {_hr(recv_rate)}/s\n"
            f"累计发送  : {_hr(total_sent)}\n"
            f"累计接收  : {_hr(total_recv)}\n"
            f"发包数    : {after.packets_sent}\n"
            f"收包数    : {after.packets_recv}\n"
            f"发送错误  : {after.errout}\n"
            f"接收错误  : {after.errin}"
        )

    except Exception as e:
        app_logger.error(f"带宽监控异常: {e}")
        return f"❌ 带宽监控失败: {e}"


# 接上文 bandwidth_tool.py 末尾补全

def _get_counters(interface_name: Optional[str]):
    """获取网络IO计数器"""
    if interface_name:
        counters = psutil.net_io_counters(pernic=True)
        return counters.get(interface_name, None)
    else:
        return psutil.net_io_counters()


def _hr(n: float) -> str:
    """字节数转人类可读格式"""
    for unit in ["B", "KB", "MB", "GB"]:
        if n < 1024:
            return f"{n:.2f} {unit}"
        n /= 1024
    return f"{n:.2f} TB"
