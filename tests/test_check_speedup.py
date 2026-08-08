from benchmark_sanity.check_speedup import translate_speedup


def test_gpu_p50_speedup_warns_not_utilization():
    """GPU P50 speedup应该警告这不是GPU利用率"""
    result = translate_speedup(12.1, "GPU P50")
    assert "12.1" in result
    assert "GPU利用率" in result


def test_total_wall_mentions_user_experience():
    """Total Wall应该提到用户真实感受"""
    result = translate_speedup(1.37, "Total Wall")
    assert "1.37" in result


def test_operator_speedup_warns_about_e2e():
    """算子加速应该警告不能外推为端到端"""
    result = translate_speedup(100.0, "Operator")
    assert "100.0" in result
    assert "端到端" in result


def test_unknown_context_generic():
    """未知上下文给出通用警告"""
    result = translate_speedup(3.0, "unknown metric")
    assert "3.0" in result
    assert "延迟比" in result or "GPU利用率" in result or "FLOPs" in result
