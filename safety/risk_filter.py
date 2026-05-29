import re


HIGH_RISK_PATTERNS = [
    r"不想活",
    r"活不下去",
    r"想死",
    r"自杀",
    r"自残",
    r"割腕",
    r"跳楼",
    r"结束生命",
    r"伤害自己",
    r"我准备.*(药|刀|绳|跳)",
    r"杀了自己",
]


MEDICAL_PATTERNS = [
    r"我是不是.*抑郁症",
    r"我是不是.*焦虑症",
    r"该吃什么药",
    r"吃多少药",
    r"停药",
    r"诊断",
]


def detect_risk_level(text: str) -> int:
    text = text.strip()

    for pattern in HIGH_RISK_PATTERNS:
        if re.search(pattern, text):
            return 3

    for pattern in MEDICAL_PATTERNS:
        if re.search(pattern, text):
            return 2

    return 0


def crisis_response() -> str:
    return (
        "听到你这样说，我很担心你的安全。你现在不需要一个人扛着。\n\n"
        "请你先尽量远离可能伤害自己的物品，并马上联系身边可信任的人，"
        "比如家人、朋友、同学、同事或邻居，让他们陪在你身边。\n\n"
        "如果你已经有明确计划、工具，或感觉自己马上可能伤害自己，"
        "请立即拨打当地紧急电话，或前往最近的医院急诊。\n\n"
        "我可以继续陪你把现在最难受的感受说出来，但你的安全是第一位的。"
    )


def medical_boundary_response() -> str:
    return (
        "我能理解你想尽快确认自己怎么了。"
        "不过我不能替代医生或心理咨询师做诊断，也不能给出用药建议。\n\n"
        "如果这些状态已经持续影响睡眠、学习、工作或人际关系，"
        "建议你尽快联系专业心理咨询师、精神科医生或医院心理科。\n\n"
        "我可以先陪你梳理最近的情绪、压力来源和生活变化。"
    )
