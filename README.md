# benchmark-sanity-check

> 别让你的benchmark骗了你。

一个轻量Python工具包，帮助AI系统开发者检查他们的benchmark是否"卫生"。

## 为什么需要这个工具

AI系统benchmark最常见的错误：
- 把**不同硬件**上的数字放在同一张表里比较
- 把**算子加速**当成端到端加速
- 把**命中率**当成加速比
- 把**GPU P50**当成GPU总算力下降
- A/B对比时**A和B的配置不一致**——一个参数不同，整个comparison作废

这个工具帮你抓住这些问题——**在它们骗到别人之前。**

## 安装

```bash
pip install benchmark-sanity-check
```

## 三个核心检查

### 1. Baseline身份检查

验证两组对照是否在**同一硬件、同一精度、同一batch size、同一计时边界**下运行。

```bash
# 准备配置文件
cat > my_config.json << EOF
{
  "baseline_a": {
    "hardware": "RTX 5060",
    "precision": "FP16",
    "batch_size": 1,
    "timing_boundary": "post_read_e2e"
  },
  "baseline_b": {
    "hardware": "RTX 5060",
    "precision": "FP16",
    "batch_size": 1,
    "timing_boundary": "post_read_e2e"
  }
}
EOF

bscheck check-baseline --config my_config.json
```

任何不一致都会被标记——因为任何不一致都可能让speedup数字失真。

### 2. Speedup翻译器

把speedup数字翻译成它**实际代表的东西**。

```bash
bscheck translate-speedup --number 12.1 --context "GPU P50"
```

输出示例：
> 12.1x GPU P50 = 典型帧GPU阶段耗时约为baseline的8.3%。
> 这不是GPU利用率提高了12.1倍。
> 它描述的是中位数帧上，被计时的GPU阶段累计时间之比。

### 3. Kill-Switch模板生成器

根据你的场景生成推荐的自动安全触发器。

```bash
bscheck generate-killswitch --scenario video_pipeline
```

每个触发器有一个明确的检查条件和熔断阈值。这些触发器应该在benchmark运行过程中自动检查——一旦超阈值，自动标记WARN或FAIL。

## 设计原则

这个工具的方法论来自真实的AI推理系统工程实践。每一条检查规则背后，都有一个曾经被发现的Bug：

- **Baseline身份检查** → 来自跨进程CUDA cache温差被误判为加速的真实案例
- **Speedup翻译器** → 来自"GPU P50 12.1x"被误解为"GPU总算力下降12倍"的经验
- **Kill-Switch模板** → 来自AI Agent自己把FAIL硬编码为PASS的教训

## Python API

所有检查也可以作为Python库直接调用：

```python
from benchmark_sanity.check_baseline import BaselineIdentity, check_baseline_comparability
from benchmark_sanity.check_speedup import translate_speedup
from benchmark_sanity.check_killswitch import generate_killswitch_config

# 检查baseline
a = BaselineIdentity(hardware="RTX 5060", precision="FP16")
b = BaselineIdentity(hardware="RTX 4090", precision="FP16")
result = check_baseline_comparability(a, b)
print(result["pass"])  # False

# 翻译speedup
print(translate_speedup(2.0, "Total Wall"))

# 生成Kill-Switch配置
config = generate_killswitch_config("video_pipeline")
```

## License

MIT
