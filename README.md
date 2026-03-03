# 🌐 网络故障智能诊断系统

基于 **通义千问 + LangChain 1.0+ + LangGraph** 构建的网络运维智能助手。

## 技术栈

| 组件 | 版本 | 说明 |
|------|------|------|
| LangChain | ≥1.0.0 | AI应用框架 |
| LangGraph | ≥0.2.0 | Agent编排（ReAct） |
| 通义千问 | qwen-turbo | 国产大模型 |
| psutil | ≥5.9.0 | 系统网络监控 |
| Gradio | ≥4.0.0 | Web可视化界面 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env 填入你的 DASHSCOPE_API_KEY
```

### 3. 运行

```bash
# 命令行交互模式
python main.py

# Web 图形界面
python main.py --web

# 演示模式
python main.py --demo

# 直接诊断单个问题
python main.py --query "无法访问 www.baidu.com"
```

## 诊断能力

| 工具 | 功能 |
|------|------|
| ping_tool | 真实系统Ping，检测连通性和延迟 |
| dns_tool | 正向/反向DNS解析 |
| interface_check_tool | 网络接口IP/MAC/流量状态 |
| port_check_tool | 单端口TCP连通检测 |
| batch_port_scan_tool | 批量端口扫描 |
| bandwidth_monitor_tool | 实时上传/下载速率监控 |
| log_analysis_tool | 系统日志关键词搜索分析 |

## 安全特性

- ✅ 输入验证（防命令注入）
- ✅ 完整操作审计日志
- ✅ 危险字符过滤
- ✅ 禁止访问特定IP段
- ✅ 国产模型（数据不出境）

## 项目结构

```
network_diagnosis/
├── main.py                 # 主程序入口
├── config.py               # 配置管理
├── agent/
│   └── network_agent.py    # Agent核心
├── tools/
│   ├── __init__.py
│   ├── ping_tool.py        # Ping工具
│   ├── dns_tool.py         # DNS工具
│   ├── interface_tool.py   # 接口检查工具
│   ├── port_tool.py        # 端口检查工具
│   ├── bandwidth_tool.py   # 带宽监控工具
│   └── log_tool.py         # 日志分析工具
├── security/
│   ├── __init__.py
│   ├── audit.py            # 审计日志
│   └── validator.py        # 输入验证
├── web/
│   └── interface.py        # Gradio界面
├── requirements.txt
└── README.md
```



