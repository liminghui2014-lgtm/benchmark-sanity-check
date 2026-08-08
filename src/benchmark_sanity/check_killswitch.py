"""Check 3: 生成benchmark安全触发器模板"""

KILLSWITCH_TEMPLATES = {
    "python_data_plane": {
        "name": "Python数据面检查",
        "description": "确认热路径中没有Python序列化/pickle",
        "check": "检查hot path中是否出现pickle.dumps/loads或Python dict的序列化操作",
        "threshold": "pickle调用次数 = 0",
        "severity": "P0",
    },
    "content_key": {
        "name": "Content-based Key检查",
        "description": "确认cache key不是对大tensor的现场hash",
        "check": "检查key生成路径是否包含MD5/SHA/hash(tensor)等操作",
        "threshold": "热路径hash操作 = 0",
        "severity": "P0",
    },
    "gatekeeper_budget": {
        "name": "门禁预算检查",
        "description": "确认变化检测的开销不超过预算",
        "check": "Gatekeeper P95 latency < native_pipeline P50 × 5%",
        "threshold": "超预算帧数 < 1%",
        "severity": "P0",
    },
    "fallback_degradation": {
        "name": "回退路径降级检查",
        "description": "确认fallback路径不比原生慢超过10%",
        "check": "Fallback P95 ≤ Native P95 × 1.10",
        "threshold": "超标帧数 = 0",
        "severity": "P0",
    },
    "p99_explosion": {
        "name": "P99爆炸检查",
        "description": "确认加速路径的P99不比原生P99慢",
        "check": "Push P99 ≤ Native P99",
        "threshold": "P99回退 ≤ 10%",
        "severity": "P0",
    },
    "output_quality": {
        "name": "输出质量检查",
        "description": "确认复用路径的输出质量不低于阈值",
        "check": "SSIM/PSNR/pixel_match vs native",
        "threshold": "SSIM mean ≥ 0.9, artifacts ≤ 20",
        "severity": "P0",
    },
}


def generate_killswitch_config(scenario: str) -> dict:
    """
    根据场景生成推荐的Kill-Switch配置。

    scenario: "video_pipeline" | "llm_inference" | "general"
    """
    if scenario == "video_pipeline":
        return {
            "scenario": "视频处理管线",
            "required": [
                KILLSWITCH_TEMPLATES["python_data_plane"],
                KILLSWITCH_TEMPLATES["content_key"],
                KILLSWITCH_TEMPLATES["gatekeeper_budget"],
                KILLSWITCH_TEMPLATES["fallback_degradation"],
                KILLSWITCH_TEMPLATES["p99_explosion"],
                KILLSWITCH_TEMPLATES["output_quality"],
            ],
            "recommended": [
                "multi_stream_crash (P1) — 多路并发崩溃检查",
                "cuda_hotpath_violation (P1) — CUDA热路径违规检查",
                "single_patch_scheduling (P1) — 单patch调度开销检查",
                "zero_payload_overhead (P1) — 零负载调度开销检查",
            ],
        }
    elif scenario == "llm_inference":
        return {
            "scenario": "LLM推理",
            "required": [
                KILLSWITCH_TEMPLATES["python_data_plane"],
                KILLSWITCH_TEMPLATES["fallback_degradation"],
                KILLSWITCH_TEMPLATES["p99_explosion"],
            ],
            "recommended": [
                "token_match_correctness (P1) — Token级别输出正确性检查",
                "perplexity_regression (P1) — 困惑度退化检查",
                "kv_cache_isolation (P1) — KV Cache隔离性检查",
            ],
        }
    else:
        return {
            "scenario": "通用",
            "required": [
                KILLSWITCH_TEMPLATES["python_data_plane"],
                KILLSWITCH_TEMPLATES["fallback_degradation"],
                KILLSWITCH_TEMPLATES["p99_explosion"],
                KILLSWITCH_TEMPLATES["output_quality"],
            ],
            "recommended": [
                "根据具体场景补充领域特定的安全检查",
            ],
        }
