# config.py - 配置管理

import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()


class Config:
    """系统全局配置"""

    # ===== API 配置 =====
    DASHSCOPE_API_KEY: str = os.getenv("DASHSCOPE_API_KEY", "")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "qwen-turbo")

    # ===== 工具超时配置(秒) =====
    PING_TIMEOUT: int = int(os.getenv("PING_TIMEOUT", "10"))
    PORT_CHECK_TIMEOUT: int = int(os.getenv("PORT_CHECK_TIMEOUT", "3"))
    DNS_TIMEOUT: int = int(os.getenv("DNS_TIMEOUT", "5"))

    # ===== 日志配置 =====
    AUDIT_LOG_FILE: str = os.getenv("AUDIT_LOG_FILE", "logs/audit.log")
    APP_LOG_FILE: str = os.getenv("APP_LOG_FILE", "logs/app.log")

    # ===== 安全配置 =====
    FORBIDDEN_IP_RANGES: list = [
        "169.254.",  # 链路本地地址
    ]

    # ===== Web界面配置 =====
    WEB_HOST: str = os.getenv("WEB_HOST", "0.0.0.0")
    WEB_PORT: int = int(os.getenv("WEB_PORT", "7860"))
    WEB_TITLE: str = "🌐 网络故障智能诊断系统"
    WEB_DESCRIPTION: str = (
        "基于通义千问大模型的网络运维智能助手\n"
        "支持: Ping检测 | DNS解析 | 端口检查 | 带宽监控 | 接口状态 | 日志分析"
    )

    @classmethod
    def validate(cls) -> None:
        """校验必要配置"""
        if not cls.DASHSCOPE_API_KEY:
            raise EnvironmentError(
                "❌ 未找到 DASHSCOPE_API_KEY\n"
                "请在 .env 文件中配置: DASHSCOPE_API_KEY=your_key"
            )


# 全局配置实例
config = Config()
