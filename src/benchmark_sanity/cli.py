"""benchmark-sanity-check CLI"""

import argparse
import json
from .check_baseline import BaselineIdentity, check_baseline_comparability
from .check_speedup import translate_speedup
from .check_killswitch import generate_killswitch_config


def main():
    parser = argparse.ArgumentParser(
        description="benchmark-sanity-check: 检查你的AI系统benchmark是否诚实"
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # check-baseline
    baseline_parser = subparsers.add_parser(
        "check-baseline",
        help="验证两组对照是否在同一条件下运行"
    )
    baseline_parser.add_argument(
        "--config", required=True,
        help="JSON配置文件路径，包含baseline_a和baseline_b的身份信息"
    )

    # translate-speedup
    speedup_parser = subparsers.add_parser(
        "translate-speedup",
        help="把speedup数字翻译成它实际代表的东西"
    )
    speedup_parser.add_argument(
        "--number", type=float, required=True,
        help="Speedup数字，如12.1"
    )
    speedup_parser.add_argument(
        "--context", required=True,
        help="上下文，如'GPU P50'、'Wall P50'、'Total Wall'、'Operator'"
    )

    # generate-killswitch
    ks_parser = subparsers.add_parser(
        "generate-killswitch",
        help="根据场景生成推荐的Kill-Switch配置"
    )
    ks_parser.add_argument(
        "--scenario", required=True,
        choices=["video_pipeline", "llm_inference", "general"],
        help="场景类型"
    )

    args = parser.parse_args()

    if args.command == "check-baseline":
        with open(args.config, encoding="utf-8") as f:
            config = json.load(f)
        a = BaselineIdentity(**config["baseline_a"])
        b = BaselineIdentity(**config["baseline_b"])
        result = check_baseline_comparability(a, b)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == "translate-speedup":
        result = translate_speedup(args.number, args.context)
        print(result)

    elif args.command == "generate-killswitch":
        result = generate_killswitch_config(args.scenario)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
