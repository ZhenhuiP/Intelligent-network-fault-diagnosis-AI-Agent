# web/interface.py - Gradio Web 界面

import gradio as gr

from config import config
from agent.network_agent import run_diagnosis
from security.audit import app_logger

# ===== 预设的快捷诊断场景 =====
PRESET_CASES = [
    "我无法访问 www.baidu.com，浏览器显示连接超时，请帮我诊断。",
    "连接内部数据库服务器 192.168.1.100 的3306端口失败，提示 connection refused。",
    "公司内网 DNS 解析很慢，访问 internal.corp.com 经常失败。",
    "我的网络接口状态异常，请检查本机所有网络接口的状态。",
    "系统日志中出现大量 timeout 错误，请帮我分析最近1小时的日志。",
    "请检查服务器 192.168.1.50 的常用端口 22,80,443,3306,6379 是否全部开放。",
    "网速很慢，请监控当前网络带宽使用情况。",
]


def diagnose(user_input: str, history: list) -> tuple:
    """
    执行诊断并更新对话历史

    参数:
        user_input: 用户输入的问题
        history   : 对话历史列表
    返回:
        (清空输入框, 更新后的历史)
    """
    if not user_input.strip():
        return "", history

    app_logger.info(f"Web诊断请求: {user_input[:80]}")
    history.append((user_input, "⏳ 正在诊断中，请稍候..."))

    try:
        result = run_diagnosis(user_input)
    except Exception as e:
        result = f"❌ 诊断失败: {str(e)}"

    # 更新最后一条历史
    history[-1] = (user_input, result)
    return "", history


def use_preset(preset_text: str) -> str:
    """点击预设场景时填入输入框"""
    return preset_text


def clear_history() -> tuple:
    """清空对话历史"""
    return [], ""


def create_web_app() -> gr.Blocks:
    """构建 Gradio Web 界面"""

    with gr.Blocks(
        title=config.WEB_TITLE,
        theme=gr.themes.Soft(),
        css="""
        .title-text { text-align: center; color: #2c3e50; }
        .desc-text  { text-align: center; color: #7f8c8d; margin-bottom: 10px; }
        .preset-btn { font-size: 12px !important; }
        """
    ) as app:

        # ===== 标题区 =====
        gr.Markdown(
            f"# 🌐 {config.WEB_TITLE}",
            elem_classes="title-text"
        )
        gr.Markdown(
            config.WEB_DESCRIPTION,
            elem_classes="desc-text"
        )

        with gr.Row():
            # ===== 左侧：主对话区 =====
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(
                    label="诊断对话",
                    height=500,
                    bubble_full_width=False,
                )

                with gr.Row():
                    user_input = gr.Textbox(
                        label="描述您的网络问题",
                        placeholder="例如：无法访问 www.baidu.com，请帮我诊断...",
                        lines=3,
                        scale=4,
                    )
                    with gr.Column(scale=1):
                        submit_btn = gr.Button(
                            "🚀 开始诊断",
                            variant="primary",
                            size="lg"
                        )
                        clear_btn = gr.Button(
                            "🗑️ 清空记录",
                            variant="secondary",
                            size="lg"
                        )

            # ===== 右侧：快捷场景区 =====
            with gr.Column(scale=1):
                gr.Markdown("### 📋 快捷诊断场景")
                gr.Markdown("点击以下场景快速填入问题：")

                preset_btns = []
                for i, case in enumerate(PRESET_CASES):
                    btn = gr.Button(
                        f"场景{i+1}: {case[:25]}...",
                        elem_classes="preset-btn",
                        size="sm"
                    )
                    preset_btns.append((btn, case))

                gr.Markdown("---")
                gr.Markdown(
                    "### 💡 使用说明\n"
                    "1. 在左侧输入框描述网络问题\n"
                    "2. 点击【开始诊断】\n"
                    "3. AI 将自动调用工具逐步排查\n"
                    "4. 等待最终诊断报告\n\n"
                    "**支持的诊断能力：**\n"
                    "- 🏓 Ping 连通性检测\n"
                    "- 🔍 DNS 解析查询\n"
                    "- 🔌 端口开放检测\n"
                    "- 📊 实时带宽监控\n"
                    "- 📡 网络接口状态\n"
                    "- 📄 系统日志分析\n"
                )

        # ===== 事件绑定 =====

        # 提交诊断
        submit_btn.click(
            fn=diagnose,
            inputs=[user_input, chatbot],
            outputs=[user_input, chatbot],
        )

        # 回车提交
        user_input.submit(
            fn=diagnose,
            inputs=[user_input, chatbot],
            outputs=[user_input, chatbot],
        )

        # 清空历史
        clear_btn.click(
            fn=clear_history,
            outputs=[chatbot, user_input],
        )

        # 预设场景按钮
        for btn, case_text in preset_btns:
            btn.click(
                fn=use_preset,
                inputs=gr.State(case_text),
                outputs=user_input,
            )

    return app


def launch_web():
    """启动 Web 服务"""
    app_logger.info(
        f"启动 Web 界面: http://{config.WEB_HOST}:{config.WEB_PORT}"
    )
    app = create_web_app()
    app.launch(
        server_name=config.WEB_HOST,
        server_port=config.WEB_PORT,
        share=False,           # 设为 True 可生成公网链接
        show_error=True,
    )
