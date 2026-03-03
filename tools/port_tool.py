# tools/port_tool.py - 端口连通性检查工具

import socket

from langchain_core.tools import tool

from config import config
from security.audit import audit_tool_call, app_logger
from security.validator import InputValidator

COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
    443: "HTTPS", 1433: "MSSQL", 3306: "MySQL",
    3389: "RDP", 5432: "PostgreSQL", 6379: "Redis",
    8080: "HTTP-Alt", 8443: "HTTPS-Alt", 27017: "MongoDB",
}


@tool
def port_check_tool(host: str, port: int) -> str:
    """
    检查目标主机的指定端口是否开放（TCP连接测试）。

    参数:
        host: 目标主机名或IP地址
        port: 端口号（1-65535）
    返回:
        端口开放状态
    """
    return _port_impl(host, port)


@tool
def batch_port_scan_tool(host: str, ports: str) -> str:
    """
    批量检查目标主机的多个端口是否开放。

    参数:
        host : 目标主机名或IP地址
        ports: 端口列表，英文逗号分隔（例如: 22,80,443,3306）
    返回:
        各端口状态汇总
    """
    return _batch_impl(host, ports)


@audit_tool_call
def _port_impl(host: str, port: int) -> str:
    """单端口检查实现"""
    try:
        host = InputValidator.validate_host(host)
        port = InputValidator.validate_port(port)
    except ValueError as e:
        return f"❌ 输入验证失败: {str(e)}"

    service = COMMON_PORTS.get(port, "未知服务")
    app_logger.info(f"端口检查: {host}:{port} ({service})")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(config.PORT_CHECK_TIMEOUT)
    try:
        ret = sock.connect_ex((host, port))
        if ret == 0:
            return (
                f"✅ {host}:{port} 开放\n"
                f"服务: {service}"
            )
        return (
            f"❌ {host}:{port} 关闭或不可达\n"
            f"服务: {service} | 错误码: {ret}"
        )
    except socket.timeout:
        return f"❌ {host}:{port} 连接超时"
    except socket.gaierror as e:
        return f"❌ 主机解析失败 {host}: {e}"
    except Exception as e:
        return f"❌ 端口检查异常: {e}"
    finally:
        sock.close()


@audit_tool_call
def _batch_impl(host: str, ports: str) -> str:
    """批量端口扫描实现"""
    try:
        host = InputValidator.validate_host(host)
    except ValueError as e:
        return f"❌ 输入验证失败: {str(e)}"

    try:
        port_list = [InputValidator.validate_port(int(p.strip()))
                     for p in ports.split(",")][:20]  # 最多20个
    except ValueError as e:
        return f"❌ 端口参数错误: {str(e)}"

    app_logger.info(f"批量扫描: {host} -> {port_list}")

    open_list, closed_list = [], []
    for p in port_list:
        service = COMMON_PORTS.get(p, "未知")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(config.PORT_CHECK_TIMEOUT)
        try:
            ret = sock.connect_ex((host, p))
            if ret == 0:
                open_list.append(f"  ✅ {p:5d}  {service}")
            else:
                closed_list.append(f"  ❌ {p:5d}  {service}")
        except Exception:
            closed_list.append(f"  ❓ {p:5d}  {service} (检测失败)")
        finally:
            sock.close()

    lines = [f"🔍 批量端口扫描: {host}", ""]
    if open_list:
        lines.append("开放端口:")
        lines.extend(open_list)
    if closed_list:
        lines.append("关闭端口:")
        lines.extend(closed_list)
    lines.append(
        f"\n统计: 开放 {len(open_list)} / 关闭 {len(closed_list)} / 共 {len(port_list)} 个"
    )
    return "\n".join(lines)
