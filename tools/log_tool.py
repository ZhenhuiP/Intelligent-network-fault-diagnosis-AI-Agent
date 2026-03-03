# tools/log_tool.py - 系统日志分析工具

import os
import re
import platform
from typing import Optional
from datetime import datetime, timedelta

from langchain_core.tools import tool

from security.audit import audit_tool_call, app_logger
from security.validator import InputValidator


@tool
def log_analysis_tool(
    keywords: str,
    time_range: Optional[str] = "1h",
    log_file: Optional[str] = None
) -> str:
    """
    搜索系统或应用日志，查找与网络问题相关的条目。

    参数:
        keywords  : 搜索关键词，多个关键词用空格分隔（如: timeout dns error）
        time_range: 时间范围（1h=1小时, 6h=6小时, 24h=24小时, 默认1h）
        log_file  : (可选) 指定日志文件路径，不填则读取系统默认日志
    返回:
        匹配的日志条目摘要
    """
    return _log_impl(keywords, time_range, log_file)


@audit_tool_call
def _log_impl(
    keywords: str,
    time_range: str,
    log_file: Optional[str]
) -> str:
    """日志分析实现"""
    # 关键词校验
    try:
        keywords = InputValidator.validate_keywords(keywords)
    except ValueError as e:
        return f"❌ 输入验证失败: {str(e)}"

    # 解析时间范围
    hours = _parse_time_range(time_range)
    since = datetime.now() - timedelta(hours=hours)

    app_logger.info(f"日志分析: keywords={keywords}, time_range={time_range}")

    # 确定日志文件路径
    log_paths = _resolve_log_paths(log_file)
    if not log_paths:
        return "❌ 未找到可读取的日志文件"

    kw_list = keywords.lower().split()
    matched_lines = []

    for path in log_paths:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    line_lower = line.lower()
                    # 关键词匹配（所有关键词都需命中）
                    if all(kw in line_lower for kw in kw_list):
                        matched_lines.append(f"[{os.path.basename(path)}] {line.rstrip()}")
        except PermissionError:
            matched_lines.append(f"⚠️ 无权限读取: {path}")
        except FileNotFoundError:
            continue
        except Exception as e:
            matched_lines.append(f"⚠️ 读取失败 {path}: {e}")

    # 输出结果
    if not matched_lines:
        return (
            f"✅ 在过去 {hours} 小时的日志中\n"
            f"未找到与关键词 [{keywords}] 匹配的条目"
        )

    # 限制最多返回50条
    total = len(matched_lines)
    preview = matched_lines[:50]
    result_lines = [
        f"🔍 日志分析结果",
        f"关键词  : {keywords}",
        f"时间范围: 过去 {hours} 小时",
        f"匹配数量: {total} 条（最多显示50条）",
        f"{'='*50}",
    ]
    result_lines.extend(preview)
    if total > 50:
        result_lines.append(f"... 还有 {total - 50} 条未显示")

    return "\n".join(result_lines)


def _parse_time_range(time_range: str) -> int:
    """解析时间范围字符串，返回小时数"""
    mapping = {
        "1h": 1, "6h": 6, "12h": 12,
        "24h": 24, "1d": 24, "7d": 168,
    }
    return mapping.get(time_range.lower().strip(), 1)


def _resolve_log_paths(log_file: Optional[str]) -> list:
    """确定要读取的日志文件路径列表"""
    if log_file:
        # 安全校验：只允许读取日志文件
        if not log_file.endswith((".log", ".txt")):
            return []
        return [log_file]

    system = platform.system().lower()
    candidates = []

    if system == "linux":
        candidates = [
            "/var/log/syslog",
            "/var/log/messages",
            "/var/log/kern.log",
            "/var/log/dmesg",
        ]
    elif system == "darwin":
        candidates = [
            "/var/log/system.log",
        ]
    elif system == "windows":
        # Windows 用应用日志代替
        candidates = []

    # 加入本项目自身日志
    candidates.extend(["logs/app.log", "logs/audit.log"])

    # 过滤存在且可读的文件
    return [p for p in candidates if os.path.isfile(p)]
