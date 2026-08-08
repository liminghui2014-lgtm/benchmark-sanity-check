from benchmark_sanity.check_baseline import (
    BaselineIdentity,
    check_baseline_comparability,
)


def test_same_baselines_pass():
    """相同配置的baseline应该通过检查"""
    a = BaselineIdentity(
        hardware="RTX 5060",
        precision="FP16",
        batch_size=1,
        timing_boundary="post_read_e2e",
    )
    b = BaselineIdentity(
        hardware="RTX 5060",
        precision="FP16",
        batch_size=1,
        timing_boundary="post_read_e2e",
    )
    result = check_baseline_comparability(a, b)
    assert result["pass"] is True
    assert len(result["issues"]) == 0


def test_different_hardware_fails():
    """不同硬件应该被标记"""
    a = BaselineIdentity(hardware="RTX 5060")
    b = BaselineIdentity(hardware="RTX 4090")
    result = check_baseline_comparability(a, b)
    assert result["pass"] is False
    assert any("硬件不同" in issue for issue in result["issues"])


def test_different_precision_fails():
    """不同精度应该被标记"""
    a = BaselineIdentity(hardware="RTX 5060", precision="FP16")
    b = BaselineIdentity(hardware="RTX 5060", precision="FP32")
    result = check_baseline_comparability(a, b)
    assert result["pass"] is False
    assert any("精度不同" in issue for issue in result["issues"])


def test_partial_fields_still_work():
    """部分字段为None时不应误报"""
    a = BaselineIdentity(hardware="RTX 5060")
    b = BaselineIdentity(hardware="RTX 5060", precision="FP16")
    # precision只在B中指定，A没有 —— 不应该报错（跳过None字段的比较）
    result = check_baseline_comparability(a, b)
    assert result["pass"] is True
