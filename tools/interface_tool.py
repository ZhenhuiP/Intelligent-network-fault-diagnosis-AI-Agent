# tools/interface_tool.py - 网络接口状态检查工具

import socket
from typing import Optional

import psutil
from langchain_core.tools import tool

from security.audit import audit_tool_call, app_logger
from security.validator import InputValidator


@tool
def interface_check_tool(interface_name: Optional[str] = None) -> str:
    """
    检查本机网络接口状态，包括IP、MAC、流量、是否启用等信息。

    参数:
        interface_name: (可选) 接口名称如 eth0/Ethernet，不填则显示所有接口
    返回:
        接口详细状态信息
    """
    return _interface_impl(interface_name)


@audit_tool_call
def _interface_impl(interface_name: Optional[str]) -> str:
    """接口检查实现（带审计）"""
    app_logger.info(f"检查网络接口: {interface_name or '全部'}")

    try:
        if_addrs = psutil.net_if_addrs()
        if_stats = psutil.net_if_stats()
        if_io    = psutil.net_io_counters(pernic=True)

        # 确定要显示的接口列表
        if interface_name:
            try:
                interface_name = InputValidator.validate_interface(interface_name)
            except ValueError as e:
                return f"❌ 输入验证失败: {str(e)}"

            targets = [n for n in if_addrs if interface_name.lower() in n.lower()]
            if not targets:
                return (
                    f"❌ 未找到接口 '{interface_name}'\n"
                    f"可用接口: {', '.join(if_addrs.keys())}"
                )
        else:
            targets = list(if_addrs.keys())

        blocks = [_format_one(n, if_addrs, if_stats, if_io) for n in targets]
        return "\n\n".join(blocks)

    except Exception as e:
        app_logger.error(f"接口检查异常: {e}")
        return f"❌ 接口检查失败: {e}"


def _format_one(name, if_addrs, if_stats, if_io) -> str:
    lines = [f"📡 接口: {name}"]

    if name in if_stats:
        s = if_stats[name]
        lines.append(f"  状态  : {'✅ UP' if s.isup else '❌ DOWN'}")
        lines.append(f"  速度  : {s.speed} Mbps" if s.speed else "  速度  : 未知")
        lines.append(f"  MTU   : {s.mtu}")

    for addr in if_addrs.get(name, []):
        if addr.family == socket.AF_INET:
            lines.append(f"  IPv4  : {addr.address}")
            lines.append(f"  掩码  : {addr.netmask}")
            if addr.broadcast:
                lines.append(f"  广播  : {addr.broadcast}")
        elif addr.family == socket.AF_INET6:
            lines.append(f"  IPv6  : {addr.address}")

    if name in if_io:
        io = if_io[name]
        lines.append(f"  发送  : {_hr(io.bytes_sent)}")
        lines.append(f"  接收  : {_hr(io.bytes_recv)}")
        if io.errin or io.errout:
            lines.append(f"  ⚠️ 错误: 入{io.errin} / 出{io.errout}")

    return "\n".join(lines)


def _hr(n: int) -> str:
    """字节数转人类可读"""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if n < 1024:
            return f"{n:.2f} {unit}"
        n /= 1024
    return f"{n:.2f} PB"
