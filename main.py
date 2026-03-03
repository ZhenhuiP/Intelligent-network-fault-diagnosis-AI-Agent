# main.py - 主程序入口

import argparse
import sys

from config import config
from security.audit import app_logger
from agent.network_agent import run_diagnosis


def run_cli_mode():
    """命令行交互模式"""
    print("=" * 60)
    print("   🌐 网络故障智能诊断系统（命令行模式）")
    print("   输入 'exit' 或 'quit' 退出")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n📌 请描述您的网络问题: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 已退出诊断系统")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "q"):
            print("👋 已退出诊断系统")
            break

        print("\n⏳ 正在诊断中，请稍候...\n")
        result = run_diagnosis(user_input)

        print("=" * 60)
        print("📋 诊断报告:")
        print("=" * 60)
        print(result)
        print("=" * 60)


def run_web_mode():
    """Web 界面模式"""
    from web.interface import launch_web
    print(f"🌐 启动 Web 界面: http://{config.WEB_HOST}:{config.WEB_PORT}")
    launch_web()


def run_demo_mode():
    """演示模式：执行预设诊断任务"""
    demo_tasks = [
        "我无法访问 www.baidu.com，浏览器显示连接超时。",
        "连接数据库 127.0.0.1 的 3306 端口失败，提示 connection refused。",
        "请检查本机所有网络接口的状态。",
    ]

    print("=" * 60)
    print("   🌐 网络故障智能诊断系统（演示模式）")
    print("=" * 60)

    for i, task in enumerate(demo_tasks, 1):
        print(f"\n{'='*60}")
        print(f"【演示任务 {i}】{task}")
        print("=" * 60)

        result = run_diagnosis(task)
        print(result)

    print(f"\n{'='*60}")
    print("✅ 演示完成")


def main():
    parser = argparse.ArgumentParser(
        description="🌐 网络故障智能诊断系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
运行模式:
  python main.py            # 默认命令行交互模式
  python main.py --web      # 启动 Web 图形界面
  python main.py --demo     # 运行预设演示任务
  python main.py --query "无法访问百度"   # 直接诊断单个问题
        """
    )

    parser.add_argument(
        "--web",
        action="store_true",
        help="启动 Gradio Web 界面"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="运行预设演示任务"
    )
    parser.add_argument(
        "--query",
        type=str,
        help="直接输入要诊断的网络问题"
    )

    args = parser.parse_args()

    # 校验配置
    try:
        config.validate()
    except EnvironmentError as e:
        print(f"❌ {e}")
        sys.exit(1)

    app_logger.info("系统启动")

    if args.web:
        run_web_mode()
    elif args.demo:
        run_demo_mode()
    elif args.query:
        print(f"\n📌 诊断问题: {args.query}\n")
        print("⏳ 正在诊断中...\n")
        result = run_diagnosis(args.query)
        print("=" * 60)
        print("📋 诊断报告:")
        print("=" * 60)
        print(result)
    else:
        run_cli_mode()


if __name__ == "__main__":
    main()
