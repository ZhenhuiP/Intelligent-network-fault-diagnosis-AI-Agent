# security/audit.py - 审计日志模块

import logging
import os
from datetime import datetime
from functools import wraps

# 确保日志目录存在
os.makedirs("logs", exist_ok=True)

# ===== 审计日志（记录所有工具调用） =====
audit_logger = logging.getLogger("audit")
audit_logger.setLevel(logging.INFO)
audit_handler = logging.FileHandler("logs/audit.log", encoding="utf-8")
audit_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
)
audit_logger.addHandler(audit_handler)

# ===== 应用日志（记录运行状态） =====
app_logger = logging.getLogger("app")
app_logger.setLevel(logging.INFO)

# 控制台输出
console_handler = logging.StreamHandler()
console_handler.setFormatter(
    logging.Formatter("[%(levelname)s] %(asctime)s - %(message)s")
)

# 文件输出
app_file_handler = logging.FileHandler("logs/app.log", encoding="utf-8")
app_file_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(name)s | %(levelname)s | %(message)s")
)

app_logger.addHandler(console_handler)
app_logger.addHandler(app_file_handler)


def audit_tool_call(func):
    """
    工具调用审计装饰器
    自动记录每次工具调用的时间、参数、结果
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        tool_name = func.__name__
        timestamp = datetime.now().isoformat()

        # 记录调用开始
        audit_logger.info(
            f"CALL_START | tool={tool_name} | "
            f"args={args} | kwargs={kwargs}"
        )

        try:
            result = func(*args, **kwargs)
            # 记录调用成功
            audit_logger.info(
                f"CALL_SUCCESS | tool={tool_name} | "
                f"result_preview={str(result)[:120]}"
            )
            return result

        except Exception as e:
            # 记录调用失败
            audit_logger.error(
                f"CALL_ERROR | tool={tool_name} | error={str(e)}"
            )
            app_logger.error(f"工具 [{tool_name}] 执行异常: {str(e)}")
            raise

    return wrapper


def log_diagnosis_session(issue: str, result: str) -> None:
    """记录完整诊断会话到审计日志"""
    audit_logger.info(
        f"SESSION | "
        f"issue={issue[:100]} | "
        f"result_preview={result[:100]}"
    )
