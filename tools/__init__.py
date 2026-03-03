# tools/__init__.py - 统一导出所有工具

from tools.ping_tool import ping_tool
from tools.dns_tool import dns_tool
from tools.interface_tool import interface_check_tool
from tools.port_tool import port_check_tool, batch_port_scan_tool
from tools.bandwidth_tool import bandwidth_monitor_tool
from tools.log_tool import log_analysis_tool

# Agent 使用的完整工具列表
ALL_TOOLS = [
    ping_tool,
    dns_tool,
    interface_check_tool,
    port_check_tool,
    batch_port_scan_tool,
    bandwidth_monitor_tool,
    log_analysis_tool,
]

__all__ = [
    "ping_tool",
    "dns_tool",
    "interface_check_tool",
    "port_check_tool",
    "batch_port_scan_tool",
    "bandwidth_monitor_tool",
    "log_analysis_tool",
    "ALL_TOOLS",
]
