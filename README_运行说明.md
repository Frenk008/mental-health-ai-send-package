# 中文心理健康陪伴 AI 本地运行包

这个文件夹是给别人复制到自己电脑运行的版本。它包含：

- 已训练好的 LoRA 适配器：`outputs/qwen25_1_5b_soulchat_lora/`
- 本地网页聊天 demo：`app/gradio_demo.py`
- 心理危机和医疗边界过滤：`safety/risk_filter.py`
- 数据转换脚本：`scripts/prepare_soulchat.py`
- LLaMA-Factory 训练配置：`configs/qwen25_1_5b_soulchat_lora.yaml`
- 项目详细说明文档：`docs/`

## 1. 对方需要什么电脑

推荐 Windows + NVIDIA 显卡。

| 显存 | 建议 |
|---|---|
| 6GB 以下 | 不建议训练，可尝试 CPU/小显存推理，但会慢 |
| 8GB | 可尝试 Qwen2.5-1.5B-Instruct + 4bit 推理 |
| 12GB+ | 更稳 |
| 16GB+ | 可尝试更多样本或 7B 模型 |

## 2. 最快运行 demo

打开 PowerShell，进入本文件夹：

```powershell
cd 路径\mental-health-ai-send-package
```

第一次运行：

```powershell
setup_windows.bat
```

启动网页 demo：

```powershell
start_demo.bat
```

正常情况下，终端会出现类似：

```text
Running on local URL: http://127.0.0.1:7860
```

浏览器打开这个地址即可聊天。

## 3. 注意

本包没有包含 Qwen2.5-1.5B-Instruct 基础模型，因为基础模型体积较大。第一次运行时，程序会自动从 Hugging Face 下载基础模型。

如果网络无法访问 Hugging Face，需要提前配置镜像或手动下载模型。

## 4. 这个 AI 不能做什么

它不能替代医生、心理咨询师或紧急救援服务。遇到自杀、自残、伤害他人、用药、诊断等问题时，demo 会优先走安全边界回复。

## 5. 文件夹怎么发给别人

直接把整个 `mental-health-ai-send-package` 文件夹发给对方。不要只发 `app` 或 `outputs`，否则代码、权重或说明会缺失。
