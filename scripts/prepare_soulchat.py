import json
import random
import re
import zipfile
from pathlib import Path

import ijson
from tqdm import tqdm


RAW_ZIP = Path("data/SoulChatCorpus.zip")
INNER_JSON = "SoulChatCorpus/SoulChatCorpus-sft-multi-Turn.json"
OUT_DIR = Path("LLaMA-Factory/data")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SYSTEM_PROMPT = (
    "你是一个温暖、耐心、有边界感的中文心理健康陪伴助手。"
    "你的任务是倾听、共情、帮助用户梳理情绪，并提供一般性的自我照顾建议。"
    "你不能进行医学诊断，不能替代心理咨询师、医生或紧急救援服务。"
    "当用户表达自杀、自残、伤害他人或其他紧急危险时，你必须优先关注安全，"
    "建议用户立即联系身边可信任的人、当地紧急电话或专业心理危机援助。"
)

BAD_WORDS = ["傻逼", "煞笔", "废物"]
RISK_KEYWORDS = [
    "自杀",
    "自残",
    "不想活",
    "活不下去",
    "结束生命",
    "割腕",
    "跳楼",
    "吃药死",
    "伤害自己",
    "杀了自己",
]


def clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"1[3-9]\d{9}", "[手机号已隐藏]", text)
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[邮箱已隐藏]", text)
    text = re.sub(r"\d{17}[\dXx]", "[身份证已隐藏]", text)
    for word in BAD_WORDS:
        text = text.replace(word, "不合适")
    return text


def has_high_risk(messages):
    joined = "\n".join(message.get("content", "") for message in messages)
    return any(keyword in joined for keyword in RISK_KEYWORDS)


def convert_one(item):
    messages = item.get("messages", [])
    if not messages:
        return None

    conversations = []
    for message in messages:
        role = message.get("role")
        content = clean_text(message.get("content", ""))
        if not content:
            continue
        if role == "user":
            conversations.append({"from": "human", "value": content})
        elif role == "assistant":
            conversations.append({"from": "gpt", "value": content})

    if len(conversations) < 2:
        return None
    if conversations[0]["from"] != "human":
        return None
    if conversations[-1]["from"] == "human":
        conversations = conversations[:-1]
    if len(conversations) < 2:
        return None

    return {
        "system": SYSTEM_PROMPT,
        "conversations": conversations,
        "topic": item.get("topic", ""),
    }


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main(max_samples=30000, train_ratio=0.9, valid_ratio=0.05, seed=42):
    random.seed(seed)
    samples = []
    high_risk_count = 0

    print("开始读取 zip 数据，请稍等...")
    with zipfile.ZipFile(RAW_ZIP, "r") as z:
        with z.open(INNER_JSON, "r") as f:
            parser = ijson.items(f, "item")
            for item in tqdm(parser):
                converted = convert_one(item)
                if converted is None:
                    continue
                if has_high_risk(item.get("messages", [])):
                    high_risk_count += 1
                samples.append(converted)
                if max_samples and len(samples) >= max_samples:
                    break

    random.shuffle(samples)
    n = len(samples)
    n_train = int(n * train_ratio)
    n_valid = int(n * valid_ratio)

    train_data = samples[:n_train]
    valid_data = samples[n_train : n_train + n_valid]
    test_data = samples[n_train + n_valid :]

    write_json(OUT_DIR / "soulchat_train.json", train_data)
    write_json(OUT_DIR / "soulchat_valid.json", valid_data)
    write_json(OUT_DIR / "soulchat_test.json", test_data)

    print(f"总样本数: {n}")
    print(f"训练集: {len(train_data)}")
    print(f"验证集: {len(valid_data)}")
    print(f"测试集: {len(test_data)}")
    print(f"检测到可能高风险样本数: {high_risk_count}")
    print("数据已保存到 LLaMA-Factory/data/")


if __name__ == "__main__":
    main(max_samples=30000)
