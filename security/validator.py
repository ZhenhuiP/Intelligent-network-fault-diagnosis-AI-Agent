# security/validator.py - 输入验证，防止注入攻击

import re
from config import config


class InputValidator:
    """输入合法性校验"""

    # 合法主机名正则
    HOSTNAME_RE = re.compile(
        r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?'
        r'(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
    )

    # 合法IP正则
    IP_RE = re.compile(
        r'^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$'
    )

    # 危险字符（防命令注入）
    DANGEROUS_RE = re.compile(r'[;&|`$<>\\\'\"()\[\]{}]')

    @classmethod
    def validate_host(cls, host: str) -> str:
        """校验主机名或IP，返回清洗后的值，非法则抛出 ValueError"""
        host = host.strip()

        if len(host) > 255:
            raise ValueError(f"主机名过长: {host[:30]}...")

        if cls.DANGEROUS_RE.search(host):
            raise ValueError(f"主机名包含非法字符: {host}")

        # 校验IP
        ip_match = cls.IP_RE.match(host)
        if ip_match:
            parts = [int(ip_match.group(i)) for i in range(1, 5)]
            if any(p > 255 for p in parts):
                raise ValueError(f"非法IP地址: {host}")
            for forbidden in config.FORBIDDEN_IP_RANGES:
                if host.startswith(forbidden):
                    raise ValueError(f"禁止访问的IP段: {host}")
            return host

        # 校验主机名
        if cls.HOSTNAME_RE.match(host):
            return host

        raise ValueError(f"非法主机名或IP格式: {host}")

    @classmethod
    def validate_port(cls, port: int) -> int:
        """校验端口号"""
        port = int(port)
        if not (1 <= port <= 65535):
            raise ValueError(f"端口号超出范围(1-65535): {port}")
        return port

    @classmethod
    def validate_interface(cls, name: str) -> str:
        """校验网络接口名称"""
        name = name.strip()
        if not re.match(r'^[a-zA-Z0-9\-_\.]{1,30}$', name):
            raise ValueError(f"非法接口名称: {name}")
        return name

    @classmethod
    def validate_keywords(cls, keywords: str) -> str:
        """校验日志搜索关键词"""
        keywords = keywords.strip()
        if not keywords:
            raise ValueError("关键词不能为空")
        if len(keywords) > 200:
            raise ValueError("关键词过长（最大200字符）")
        if cls.DANGEROUS_RE.search(keywords):
            raise ValueError(f"关键词包含非法字符: {keywords}")
        return keywords
