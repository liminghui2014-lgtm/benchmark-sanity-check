"""Check 1: 验证两组对照是否真正可比"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class BaselineIdentity:
    """baseline必须声明的身份信息"""
    hardware: Optional[str] = None       # GPU型号
    input_shape: Optional[str] = None    # 输入shape
    precision: Optional[str] = None      # FP16/FP32/INT8
    framework: Optional[str] = None      # PyTorch/TensorRT/ONNX
    batch_size: Optional[int] = None
    timing_boundary: Optional[str] = None  # 计时从哪里到哪里


def check_baseline_comparability(
    baseline_a: BaselineIdentity,
    baseline_b: BaselineIdentity,
) -> dict:
    """
    对比两组baseline是否在同一条件下运行。

    返回: {"pass": bool, "issues": list[str], "suggestion": str}
    """
    issues = []

    if baseline_a.hardware and baseline_b.hardware:
        if baseline_a.hardware != baseline_b.hardware:
            issues.append(
                f"硬件不同: A={baseline_a.hardware}, B={baseline_b.hardware}"
            )

    if baseline_a.precision and baseline_b.precision:
        if baseline_a.precision != baseline_b.precision:
            issues.append(
                f"精度不同: A={baseline_a.precision}, B={baseline_b.precision}"
            )

    if baseline_a.batch_size is not None and baseline_b.batch_size is not None:
        if baseline_a.batch_size != baseline_b.batch_size:
            issues.append(
                f"batch size不同: A={baseline_a.batch_size}, B={baseline_b.batch_size}"
            )

    if baseline_a.timing_boundary and baseline_b.timing_boundary:
        if baseline_a.timing_boundary != baseline_b.timing_boundary:
            issues.append(
                f"计时边界不同: A={baseline_a.timing_boundary}, B={baseline_b.timing_boundary}"
            )

    if baseline_a.input_shape and baseline_b.input_shape:
        if baseline_a.input_shape != baseline_b.input_shape:
            issues.append(
                f"输入shape不同: A={baseline_a.input_shape}, B={baseline_b.input_shape}"
            )

    return {
        "pass": len(issues) == 0,
        "issues": issues,
        "suggestion": _get_suggestion(issues),
    }


def _get_suggestion(issues: list[str]) -> str:
    if not issues:
        return "Baseline对照条件一致，可以进行比较。"

    return (
        f"发现{len(issues)}个不一致项。"
        f"任何一项不一致都可能导致speedup数字失真。"
        f"建议先对齐所有条件再运行benchmark。"
    )
