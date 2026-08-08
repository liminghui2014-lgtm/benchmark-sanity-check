from benchmark_sanity.check_killswitch import generate_killswitch_config


def test_video_pipeline_has_6_required():
    config = generate_killswitch_config("video_pipeline")
    assert config["scenario"] == "视频处理管线"
    assert len(config["required"]) == 6
    assert len(config["recommended"]) == 4


def test_llm_inference_has_3_required():
    config = generate_killswitch_config("llm_inference")
    assert len(config["required"]) == 3


def test_general_has_4_required():
    config = generate_killswitch_config("general")
    assert len(config["required"]) == 4
