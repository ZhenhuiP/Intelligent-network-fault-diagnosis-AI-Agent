# agent/network_agent.py - Agent 核心（LangChain 1.0+）

from langchain_community.chat_models import ChatTongyi
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from config import config
from security.audit import app_logger, log_diagnosis_session
from tools import ALL_TOOLS


# ===== 系统提示词 =====
SYSTEM_PROMPT = """你是一位专业的网络故障诊断专家，拥有丰富的网络运维经验。

你的职责：
1. 理解用户描述的网络问题
2. 合理选择并调用诊断工具进行检测
3. 综合分析检测结果，给出专业诊断
4. 提供清晰、可操作的解决建议

可用工具：
- ping_tool           : 检测网络连通性
- dns_tool            : DNS解析/反向解析
- interface_check_tool: 查看本机网络接口状态
- port_check_tool     : 检查单个端口是否开放
- batch_port_scan_tool: 批量扫描多个端口
- bandwidth_monitor_tool: 监控实时带宽速率
- log_analysis_tool   : 分析系统日志

诊断原则：
- 先从基础检查开始（ping → DNS → 端口）
- 根据每步结果决定下一步操作
- 发现问题后深入排查，不要遗漏
- 最终给出完整的诊断报告和解决方案

回复要求：
- 使用中文回复
- 诊断报告结构清晰
- 解决建议具体可操作
- 对专业术语适当解释
"""


def create_network_agent():
    """
    创建网络诊断 Agent（LangChain 1.0+ / LangGraph）

    返回:
        compiled graph（可直接 .invoke() 调用）
    """
    # 校验配置
    config.validate()

    # 初始化通义千问模型
    llm = ChatTongyi(
        model_name=config.MODEL_NAME,
        dashscope_api_key=config.DASHSCOPE_API_KEY,
        streaming=False,
    )

    # 使用 LangGraph 创建 ReAct Agent（LangChain 1.0+ 推荐方式）
    agent = create_react_agent(
        model=llm,
        tools=ALL_TOOLS,
        prompt=SYSTEM_PROMPT,
    )

    app_logger.info(f"Agent 初始化成功，模型: {config.MODEL_NAME}，工具数: {len(ALL_TOOLS)}")
    return agent


def run_diagnosis(issue: str) -> str:
    """
    执行一次网络诊断任务

    参数:
        issue: 用户描述的网络问题
    返回:
        Agent 最终诊断结果文本
    """
    app_logger.info(f"开始诊断: {issue[:80]}")

    try:
        agent = create_network_agent()

        # LangChain 1.0+ / LangGraph 调用方式
        result = agent.invoke({
            "messages": [HumanMessage(content=issue)]
        })

        # 提取最后一条 AI 消息作为最终结果
        messages = result.get("messages", [])
        final_answer = ""
        for msg in reversed(messages):
            if isinstance(msg, AIMessage) and msg.content:
                final_answer = msg.content
                break

        if not final_answer:
            final_answer = "⚠️ Agent 未返回有效诊断结果"

        # 记录审计日志
        log_diagnosis_session(issue, final_answer)
        app_logger.info(f"诊断完成，结果长度: {len(final_answer)} 字符")

        return final_answer

    except EnvironmentError as e:
        app_logger.error(f"配置错误: {e}")
        return f"❌ 配置错误: {str(e)}"
    except Exception as e:
        import traceback
        app_logger.error(f"诊断异常: {e}\n{traceback.format_exc()}")
        return f"❌ 诊断过程发生异常: {str(e)}"


def run_diagnosis_stream(issue: str):
    """
    流式执行诊断（用于 Web 界面实时显示）

    参数:
        issue: 用户描述的网络问题
    生成:
        逐步产出的诊断过程文本
    """
    app_logger.info(f"流式诊断: {issue[:80]}")

    try:
        agent = create_network_agent()

        # 流式调用
        for chunk in agent.stream({
            "messages": [HumanMessage(content=issue)]
        }):
            # chunk 格式: {"agent": {"messages": [...]}} 或 {"tools": {...}}
            if "agent" in chunk:
                msgs = chunk["agent"].get("messages", [])
                for msg in msgs:
                    if isinstance(msg, AIMessage) and msg.content:
                        yield msg.content

            elif "tools" in chunk:
                # 工具调用过程，可选择性输出
                msgs = chunk["tools"].get("messages", [])
                for msg in msgs:
                    if hasattr(msg, "content") and msg.content:
                        yield f"\n🔧 工具返回: {msg.content[:200]}...\n"

    except Exception as e:
        import traceback
        app_logger.error(f"流式诊断异常: {e}\n{traceback.format_exc()}")
        yield f"❌ 诊断异常: {str(e)}"
