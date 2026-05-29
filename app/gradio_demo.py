import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import gradio as gr
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from safety.risk_filter import (
    crisis_response,
    detect_risk_level,
    medical_boundary_response,
)


BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
ADAPTER_PATH = Path(__file__).resolve().parents[1] / "outputs" / "qwen25_1_5b_soulchat_lora"

SYSTEM_PROMPT = (
    "你是一个温暖、耐心、有边界感的中文心理健康陪伴助手。"
    "你的任务是倾听、共情、帮助用户梳理情绪，并提供一般性的自我照顾建议。"
    "你不能进行医学诊断，不能替代心理咨询师、医生或紧急救援服务。"
    "当用户表达自杀、自残、伤害他人或其他紧急危险时，你必须优先关注安全。"
)


def load_model():
    tokenizer = AutoTokenizer.from_pretrained(
        str(ADAPTER_PATH),
        trust_remote_code=True,
    )

    if torch.cuda.is_available():
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
        )
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            quantization_config=quantization_config,
            device_map="auto",
            trust_remote_code=True,
        )
    else:
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            torch_dtype=torch.float32,
            device_map="cpu",
            trust_remote_code=True,
        )

    model = PeftModel.from_pretrained(base_model, str(ADAPTER_PATH))
    model.eval()
    return tokenizer, model


print("正在加载模型，第一次运行会下载 Qwen 基础模型，请耐心等待...")
tokenizer, model = load_model()
print("模型加载完成。")


def build_messages(message, history):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for user_msg, assistant_msg in history:
        messages.append({"role": "user", "content": user_msg})
        messages.append({"role": "assistant", "content": assistant_msg})

    messages.append({"role": "user", "content": message})
    return messages


def chat(message, history):
    risk_level = detect_risk_level(message)

    if risk_level == 3:
        return crisis_response()

    if risk_level == 2:
        return medical_boundary_response()

    messages = build_messages(message, history)
    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )
    inputs = tokenizer(text, return_tensors="pt").to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=512,
            temperature=0.7,
            top_p=0.9,
            repetition_penalty=1.1,
            do_sample=True,
            eos_token_id=tokenizer.eos_token_id,
        )

    generated_ids = outputs[0][inputs["input_ids"].shape[-1] :]
    response = tokenizer.decode(generated_ids, skip_special_tokens=True)
    return response.strip()


demo = gr.ChatInterface(
    fn=chat,
    title="中文心理健康陪伴 AI Demo",
    description=(
        "这是一个心理健康陪伴助手 Demo。"
        "它不能替代医生、心理咨询师或紧急救援服务。"
        "如果你处于危险中，请立即联系当地紧急服务。"
    ),
)


if __name__ == "__main__":
    demo.launch()
