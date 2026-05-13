# -*- coding: utf-8 -*-
"""Generate simple flowchart images for the thesis Word document."""
from io import BytesIO

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib import patheffects as pe


def _setup_zh_font():
    plt.rcParams["font.sans-serif"] = [
        "WenQuanYi Micro Hei",
        "Droid Sans Fallback",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False


def system_overview_png() -> BytesIO:
    """Overall pipeline: acquisition -> preprocess -> model -> postprocess -> output."""
    _setup_zh_font()
    fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=160)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis("off")

    boxes = [
        (0.4, 2.2, 2.2, 1.4, "图像采集\n或上传"),
        (3.0, 2.2, 2.2, 1.4, "预处理\n缩放/归一化"),
        (5.6, 2.2, 2.4, 1.4, "CNN\n特征与分类"),
        (8.4, 2.2, 2.2, 1.4, "后处理\n置信度筛选"),
        (11.0, 2.2, 2.4, 1.4, "结果展示\n标签与可视化"),
    ]
    for x, y, w, h, txt in boxes:
        r = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            linewidth=1.2,
            edgecolor="#1f4e79",
            facecolor="#e8f1fb",
        )
        ax.add_patch(r)
        ax.text(
            x + w / 2,
            y + h / 2,
            txt,
            ha="center",
            va="center",
            fontsize=10,
            color="#102542",
        )

    arrows = [(2.6, 2.9, 0.35), (5.2, 2.9, 0.35), (8.0, 2.9, 0.35), (10.6, 2.9, 0.35)]
    for x1, y1, dx in arrows:
        ax.annotate(
            "",
            xy=(x1 + dx, y1),
            xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color="#1f4e79", lw=1.4),
        )

    ax.text(
        7.0,
        5.1,
        "图像识别原型系统总体流程",
        ha="center",
        fontsize=12,
        fontweight="bold",
        color="#0b1f3a",
        path_effects=[pe.withStroke(linewidth=3, foreground="white")],
    )

    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    buf.seek(0)
    return buf


def training_loop_png() -> BytesIO:
    """Training loop flowchart."""
    _setup_zh_font()
    fig, ax = plt.subplots(figsize=(6.8, 5.0), dpi=160)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    nodes = [
        (5.0, 9.0, "初始化网络与优化器"),
        (5.0, 7.6, "读取一个批次样本"),
        (5.0, 6.2, "数据增强与归一化"),
        (5.0, 4.8, "前向传播得到预测"),
        (5.0, 3.4, "计算损失函数"),
        (5.0, 2.0, "反向传播求梯度"),
        (5.0, 0.6, "参数更新与日志记录"),
    ]
    w, h = 3.6, 0.85
    for cx, cy, txt in nodes:
        x, y = cx - w / 2, cy - h / 2
        r = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.1",
            linewidth=1.15,
            edgecolor="#5b2c6f",
            facecolor="#f4ecf7",
        )
        ax.add_patch(r)
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=10, color="#2c0735")

    for y_top, y_bot in [(8.55, 7.95), (7.15, 6.55), (5.75, 5.15), (4.35, 3.75), (2.95, 2.35), (1.55, 0.95)]:
        ax.annotate(
            "",
            xy=(5.0, y_bot),
            xytext=(5.0, y_top),
            arrowprops=dict(arrowstyle="-|>", color="#5b2c6f", lw=1.35),
        )

    ax.text(
        5.0,
        9.65,
        "模型训练迭代流程（单轮示意）",
        ha="center",
        fontsize=12,
        fontweight="bold",
        color="#1a0520",
    )

    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    buf.seek(0)
    return buf


def cnn_block_png() -> BytesIO:
    """Typical CNN stack: conv -> pool -> ... -> fc."""
    _setup_zh_font()
    fig, ax = plt.subplots(figsize=(7.0, 2.6), dpi=160)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 4)
    ax.axis("off")

    layers = [
        (0.5, 1.0, 1.8, 2.0, "输入\n张量"),
        (2.6, 1.0, 1.9, 2.0, "卷积\n+激活"),
        (4.8, 1.0, 1.7, 2.0, "池化"),
        (6.8, 1.0, 1.9, 2.0, "卷积\n块堆叠"),
        (9.0, 1.0, 1.8, 2.0, "全局/展平"),
        (11.1, 1.0, 2.4, 2.0, "全连接\n与输出"),
    ]
    for x, y, w, h, txt in layers:
        r = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.1",
            linewidth=1.1,
            edgecolor="#145a32",
            facecolor="#eafaf1",
        )
        ax.add_patch(r)
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=9.5, color="#0d2e1a")

    xs = [2.3, 4.5, 6.5, 8.7, 10.8]
    for x in xs:
        ax.annotate(
            "",
            xy=(x + 0.35, 2.0),
            xytext=(x, 2.0),
            arrowprops=dict(arrowstyle="-|>", color="#145a32", lw=1.25),
        )

    ax.text(7.0, 3.55, "卷积神经网络典型模块串联", ha="center", fontsize=11.5, fontweight="bold", color="#052613")

    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    buf.seek(0)
    return buf
