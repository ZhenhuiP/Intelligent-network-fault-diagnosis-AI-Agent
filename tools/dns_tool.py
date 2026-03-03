# tools/dns_tool.py - 真实 DNS 解析工具

import re
import socket

from langchain_core.tools import tool

from config import config
from security.audit import audit_tool_call, app_logger
from security.validator import InputValidator

_IP_RE = re.compile(r'^(\d{1,3}\.){3}\d{1,3}$')


@tool
def dns_tool(hostname: str) -> str:
    """
    解析主机名获取IP地址（正向解析），或对IP进行反向解析获取主机名。

    参数:
        hostname: 主机名（如 www.baidu.com）或IP地址（如 114.114.114.114）
    返回:
        DNS解析结果
    """
    return _dns_impl(hostname)


@audit_tool_call
def _dns_impl(hostname: str) -> str:
    """DNS 工具实现（带审计）"""
    try:
        hostname = InputValidator.validate_host(hostname)
    except ValueError as e:
        return f"❌ 输入验证失败: {str(e)}"

    app_logger.info(f"DNS解析: {hostname}")
    socket.setdefaulttimeout(config.DNS_TIMEOUT)

    # 判断输入是IP还是主机名
    if _IP_RE.match(hostname):
        return _reverse_lookup(hostname)
    else:
        return _forward_lookup(hostname)


def _forward_lookup(hostname: str) -> str:
    """正向解析: 主机名 -> IP"""
    try:
        infos = socket.getaddrinfo(hostname, None)
        ips = list({info[4][0] for info in infos})
        ip_str = "\n  ".join(ips)
        return (
            f"✅ DNS正向解析: {hostname}\n"
            f"IP地址列表:\n  {ip_str}"
        )
    except socket.gaierror as e:
        return f"❌ DNS解析失败 [{hostname}]: {e}"
    except socket.timeout:
        return f"❌ DNS解析超时 [{hostname}]"
    except Exception as e:
        return f"❌ DNS异常: {e}"


def _reverse_lookup(ip: str) -> str:
    """反向解析: IP -> 主机名"""
    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        return (
            f"✅ DNS反向解析: {ip}\n"
            f"主机名: {hostname}"
        )
    except socket.herror:
        return f"⚠️ {ip} 无反向DNS记录（PTR记录不存在）"
    except socket.timeout:
        return f"❌ 反向DNS解析超时 [{ip}]"
    except Exception as e:
        return f"❌ 反向DNS异常: {e}"
