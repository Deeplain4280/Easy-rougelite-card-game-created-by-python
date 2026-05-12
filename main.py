# 程序唯一主入口
import tkinter as tk
from game_gui import GameGUI  # 导入重构后的GUI核心类


def main():
    """
    程序主函数：初始化主窗口并启动游戏
    """
    # 1. 创建Tkinter主窗口（程序根窗口）
    root = tk.Tk()

    # 2. 主窗口基础配置（可选，可根据需求调整）
    # 窗口标题（若GUI类已设置，此处可省略，优先级低于GUI类内部设置）
    root.title("Rouge斗地主 - 单人闯关模式")
    # 窗口最小尺寸（防止用户缩小窗口导致布局混乱）
    root.minsize(800, 600)
    # 窗口居中显示（优化用户体验，可选）
    center_window(root, 1200, 700)

    # 3. 实例化GUI核心类，传入主窗口
    game_application = GameGUI(root)

    # 4. 启动Tkinter主消息循环（程序运行入口）
    root.mainloop()


def center_window(window, width, height):
    """
    辅助函数：将窗口居中显示（可选功能，提升用户体验）
    :param window: 要居中的窗口对象
    :param width: 窗口目标宽度
    :param height: 窗口目标高度
    """
    # 获取屏幕宽度和高度
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    # 计算窗口左上角坐标
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    # 设置窗口位置和大小
    window.geometry(f"{width}x{height}+{x}+{y}")


# 程序启动入口（Python规范写法）
if __name__ == "__main__":
    # 可选：添加程序启动提示（控制台输出）
    print("=" * 30)
    print("Rouge斗地主 启动中...")
    print("资源目录：./assets")
    print("支持资源：普通牌、特殊牌、藏品")
    print("=" * 30)
    # 调用主函数启动程序
    main()