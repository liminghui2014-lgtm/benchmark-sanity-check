"""Check 2: 把speedup数字翻译成它实际代表的东西"""


def translate_speedup(number: float, context: str) -> str:
    """
    输入一个speedup数字和上下文，输出它实际代表什么。

    示例:
    >>> print(translate_speedup(12.1, "GPU P50"))
    """
    savings_pct = round((1 - 1 / number) * 100, 1)

    if "GPU P50" in context or "gpu p50" in context:
        return (
            f"{number}x GPU P50 = 典型帧GPU阶段耗时约为baseline的{round(1/number*100, 1)}%。\n"
            f"这不是GPU利用率提高了{number}倍。\n"
            f"它描述的是中位数帧上，被计时的GPU阶段累计时间之比。\n"
            + _gpu_p50_warning(number)
        )

    if "Wall P50" in context or "wall p50" in context:
        return (
            f"{number}x Wall P50 = 逐帧端到端延迟中位数约为baseline的{round(1/number*100, 1)}%。\n"
            f"这包含了帧读取、CPU编排、GPU阶段和同步。\n"
            f"对应节省时间约{savings_pct}%。"
        )

    if "Total Wall" in context or "total wall" in context:
        return (
            f"{number}x 完整视频加速 = 处理整段视频所需现实时间约为baseline的{round(1/number*100, 1)}%。\n"
            f"这是最接近「用户真实感受」的指标。\n"
            f"对应耗时下降约{savings_pct}%。"
        )

    if "Operator" in context or "算子" in context:
        return (
            f"{number}x 算子加速 = 单个算子的执行时间之比。\n"
            f"[!] 这通常不能外推为端到端加速。\n"
            f"如果该算子只占总时间的0.1%，即使100x加速，端到端最多快0.1%。"
        )

    # 通用翻译
    return (
        f"{number}x = baseline耗时 / 实测耗时。\n"
        f"对应节省时间约{savings_pct}%。\n"
        f"[!] 请确认这个数字代表的是延迟比、GPU利用率比、还是FLOPs比。\n"
        f"三者的含义完全不同，不能互换。"
    )


def _gpu_p50_warning(number: float) -> str:
    if number > 5:
        return (
            f"[!] GPU P50为{number}x时，通常意味着被测路径在多数帧跳过了昂贵模块"
            f"（如detector/tracker），而baseline每帧都完整运行。"
            f"这不代表GPU总算力消耗下降到1/{number}。"
        )
    return ""
