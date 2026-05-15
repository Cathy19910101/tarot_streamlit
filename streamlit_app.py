"""
🔮 塔罗牌占卜 - Streamlit 移动端版
支持 1张/3张/5张 牌阵，自动匹配牌面图片，正逆位解读。
"""
import streamlit as st
import random
import os
import glob
import re
import time
import json
import urllib.request
from PIL import Image

# ═══════════════════════════════════════
# 页面配置
# ═══════════════════════════════════════
st.set_page_config(
    page_title="塔罗牌占卜",
    page_icon="🔮",
    layout="centered",
)

# ═══════════════════════════════════════
# 牌阵定义
# ═══════════════════════════════════════
SPREADS = {
    1: {"name": "🔮 单张指引", "positions": ["今日指引"]},
    3: {"name": "⏳ 时间之箭", "positions": ["过去", "现在", "未来"]},
    5: {"name": "⭐ 五芒星阵", "positions": ["现状", "挑战", "过去", "未来", "结果"]},
}

# ═══════════════════════════════════════
# 78张塔罗牌数据
# ═══════════════════════════════════════
TAROT_CARDS = [
    # ── 大阿卡纳 22张 ──
    {"name": "0 愚人", "upright": "自由、新开始、天真、冒险、无畏，代表全新的旅程与开放心态",
     "reversed": "鲁莽、冲动、迷茫、不计后果，提醒你谨慎行事"},
    {"name": "1 魔术师", "upright": "创造力、行动力、资源充足、沟通能力强，万事俱备只欠行动",
     "reversed": "拖延、能力未发挥、欺骗、计划落空，需要集中注意力"},
    {"name": "2 女祭司", "upright": "直觉、智慧、冷静、隐秘的知识，适合倾听内心声音",
     "reversed": "忽略直觉、情绪混乱、封闭内心、缺乏思考"},
    {"name": "3 女皇", "upright": "丰收、温柔、母爱、创造力、物质富足", "reversed": "懒散、浪费、情绪化、缺乏安全感"},
    {"name": "4 皇帝", "upright": "权威、领导力、秩序、自律、稳定可靠", "reversed": "固执、专制、缺乏控制、过于强硬"},
    {"name": "5 教皇", "upright": "指引、传统、学习、贵人相助、精神信仰", "reversed": "叛逆、固执己见、被规则束缚、孤立无援"},
    {"name": "6 恋人", "upright": "爱情、选择、和谐、吸引力、重要决定", "reversed": "分手、矛盾、选择困难、不合拍"},
    {"name": "7 战车", "upright": "胜利、意志、坚持、掌控、勇往直前", "reversed": "失败、失控、冲突、半途而废"},
    {"name": "8 力量", "upright": "勇气、耐心、温柔的力量、内在强大", "reversed": "恐惧、自卑、冲动、缺乏自控"},
    {"name": "9 隐者", "upright": "内省、孤独、寻找真相、反思、暂停", "reversed": "孤独自闭、逃避现实、拒绝帮助"},
    {"name": "10 命运之轮", "upright": "转机、好运、变化、宿命、新机会", "reversed": "停滞、霉运、抗拒改变、时机未到"},
    {"name": "11 正义", "upright": "公平、真相、因果、理智决定", "reversed": "不公、偏见、逃避责任、纠结"},
    {"name": "12 倒吊人", "upright": "奉献、换个角度看问题、等待、牺牲", "reversed": "抱怨、不愿付出、拖延、自我消耗"},
    {"name": "13 死神", "upright": "结束、重生、转变、告别过去、全新阶段", "reversed": "抗拒改变、停滞不前、旧循环重复"},
    {"name": "14 节制", "upright": "平衡、耐心、调和、自律、稳步前进", "reversed": "极端、放纵、失衡、急躁"},
    {"name": "15 恶魔", "upright": "欲望、束缚、物质、沉迷、负面情绪", "reversed": "解脱、挣脱束缚、看清真相、自由"},
    {"name": "16 高塔", "upright": "突发变化、颠覆、觉醒、意外事件", "reversed": "恐惧改变、拖延危机、拒绝真相"},
    {"name": "17 星星", "upright": "希望、信心、平静、灵感、美好未来", "reversed": "绝望、迷茫、失去信心、焦虑"},
    {"name": "18 月亮", "upright": "不安、幻觉、潜意识、隐藏的真相、恐惧", "reversed": "看清真相、克服恐惧、内心平静"},
    {"name": "19 太阳", "upright": "成功、快乐、活力、光明、幸福、热情", "reversed": "低落、孤独、失去热情、不自信"},
    {"name": "20 审判", "upright": "觉醒、重生、反思、召唤、新机会", "reversed": "自我否定、拖延、不愿面对过去"},
    {"name": "21 世界", "upright": "完成、成功、圆满、收获、旅程结束", "reversed": "未完成、遗憾、停滞、欠缺收尾"},

    # ── 小阿卡纳：权杖 ──
    {"name": "权杖一", "upright": "新计划、灵感、行动力、创造契机", "reversed": "拖延、缺乏动力、计划受阻"},
    {"name": "权杖二", "upright": "规划、选择、展望、准备行动", "reversed": "犹豫、迷茫、计划停滞"},
    {"name": "权杖三", "upright": "远见、合作、进展、等待结果", "reversed": "孤立、失望、进度缓慢"},
    {"name": "权杖四", "upright": "庆祝、稳定、家园、圆满小成果", "reversed": "不安、动荡、缺乏归属感"},
    {"name": "权杖五", "upright": "竞争、冲突、内耗、争论", "reversed": "和解、平息矛盾、避免冲突"},
    {"name": "权杖六", "upright": "胜利、自信、认可、进步", "reversed": "失败、自卑、流言、挫折"},
    {"name": "权杖七", "upright": "坚持、防御、勇气、不放弃", "reversed": "放弃、压力过大、妥协"},
    {"name": "权杖八", "upright": "快速进展、消息、顺利、高效", "reversed": "延误、阻碍、沟通不畅"},
    {"name": "权杖九", "upright": "警惕、坚持、防御、疲惫但不放弃", "reversed": "崩溃、放弃、过度防备"},
    {"name": "权杖十", "upright": "压力、负担、责任过重、劳累", "reversed": "放下负担、解脱、寻求帮助"},
    {"name": "权杖侍从", "upright": "热情、消息、新机会、好奇心", "reversed": "冲动、三分钟热度、消息延迟"},
    {"name": "权杖骑士", "upright": "行动力、热情、直率、快速推进", "reversed": "急躁、鲁莽、冲动、半途而废"},
    {"name": "权杖王后", "upright": "热情、独立、魅力、领导力", "reversed": "情绪化、善妒、急躁"},
    {"name": "权杖国王", "upright": "领导力、稳重、掌控力、远见", "reversed": "专制、固执、冲动决策"},

    # ── 圣杯 ──
    {"name": "圣杯一", "upright": "新感情、喜悦、治愈、内心满足", "reversed": "情感空虚、冷漠、情绪低落"},
    {"name": "圣杯二", "upright": "和谐、爱情、合作、双向奔赴", "reversed": "不合、沟通不畅、关系失衡"},
    {"name": "圣杯三", "upright": "聚会、快乐、友谊、庆祝", "reversed": "孤独、不合群、小团体矛盾"},
    {"name": "圣杯四", "upright": "不满、倦怠、忽视机会、内省", "reversed": "重新振作、抓住机会、走出迷茫"},
    {"name": "圣杯五", "upright": "悲伤、失落、遗憾、沉浸过去", "reversed": "走出伤痛、看到希望、放下过去"},
    {"name": "圣杯六", "upright": "怀旧、童年、纯真、旧人、温暖", "reversed": "沉溺过去、不愿成长、离别"},
    {"name": "圣杯七", "upright": "幻想、选择多、迷茫、不切实际", "reversed": "看清现实、做出选择、专注"},
    {"name": "圣杯八", "upright": "离开、追寻、放下、寻找新方向", "reversed": "逃避、不敢离开、原地徘徊"},
    {"name": "圣杯九", "upright": "满足、愿望达成、喜悦、小幸福", "reversed": "不满足、空虚、表面快乐"},
    {"name": "圣杯十", "upright": "家庭幸福、圆满、情感满足、和谐", "reversed": "家庭矛盾、不和谐、失落"},
    {"name": "圣杯侍从", "upright": "温柔、爱意、消息、浪漫", "reversed": "情绪化、幼稚、单相思"},
    {"name": "圣杯骑士", "upright": "浪漫、体贴、温柔、深情", "reversed": "情绪化、不切实际、优柔寡断"},
    {"name": "圣杯王后", "upright": "温柔、包容、治愈、直觉强", "reversed": "敏感、情绪化、过度付出"},
    {"name": "圣杯国王", "upright": "成熟、稳重、包容、情绪稳定", "reversed": "冷漠、压抑情绪、控制欲"},

    # ── 宝剑 ──
    {"name": "宝剑一", "upright": "真相、决断、理智、新观念", "reversed": "谎言、犹豫、思维混乱"},
    {"name": "宝剑二", "upright": "逃避、拒绝、僵局、自我封闭", "reversed": "面对真相、解开纠结、沟通"},
    {"name": "宝剑三", "upright": "伤心、痛苦、背叛、言语伤害", "reversed": "治愈、放下、走出伤痛"},
    {"name": "宝剑四", "upright": "休息、静养、暂停、恢复能量", "reversed": "焦躁、无法休息、过度劳累"},
    {"name": "宝剑五", "upright": "争吵、冲突、失败、自私", "reversed": "和解、放下输赢、平息矛盾"},
    {"name": "宝剑六", "upright": "过渡、平静离开、缓慢治愈", "reversed": "停滞、放不下、情绪反复"},
    {"name": "宝剑七", "upright": "策略、隐瞒、小聪明、暗中行动", "reversed": "诚实、被发现、放弃欺骗"},
    {"name": "宝剑八", "upright": "束缚、自我限制、迷茫、无助", "reversed": "解脱、看清真相、自由"},
    {"name": "宝剑九", "upright": "焦虑、失眠、恐惧、精神压力", "reversed": "放松、缓解焦虑、走出阴影"},
    {"name": "宝剑十", "upright": "结束、彻底完结、沉重打击", "reversed": "重生、触底反弹、告别痛苦"},
    {"name": "宝剑侍从", "upright": "警觉、消息、思考、敏锐", "reversed": "多疑、谣言、粗心、焦虑"},
    {"name": "宝剑骑士", "upright": "果断、理智、快速、直言", "reversed": "冲动、尖锐、急躁、伤人"},
    {"name": "宝剑王后", "upright": "理智、独立、果断、洞察力强", "reversed": "冷漠、尖锐、挑剔"},
    {"name": "宝剑国王", "upright": "理智、公正、权威、清晰判断", "reversed": "冷酷、固执、过于严厉"},

    # ── 星币 ──
    {"name": "星币一", "upright": "物质机会、金钱、稳定、新资源", "reversed": "财务损失、机会流失、不稳定"},
    {"name": "星币二", "upright": "平衡、灵活、多任务、周转", "reversed": "失衡、顾此失彼、财务混乱"},
    {"name": "星币三", "upright": "合作、专业、学习、进展顺利", "reversed": "不合、拖延、缺乏配合"},
    {"name": "星币四", "upright": "稳定、保守、守住财富、安全", "reversed": "吝啬、固执、不愿分享、被困"},
    {"name": "星币五", "upright": "贫困、困难、孤独、物质匮乏", "reversed": "好转、帮助、走出困境"},
    {"name": "星币六", "upright": "给予、收获、公平、帮助", "reversed": "不公、自私、利用与被利用"},
    {"name": "星币七", "upright": "等待收获、反思、长期规划", "reversed": "急躁、放弃、急于求成"},
    {"name": "星币八", "upright": "努力、专注、技能提升、勤奋", "reversed": "懒散、敷衍、缺乏耐心"},
    {"name": "星币九", "upright": "富足、独立、享受、成果", "reversed": "空虚、浪费、依赖他人"},
    {"name": "星币十", "upright": "家族、财富、圆满、传承", "reversed": "家庭矛盾、财务问题、不圆满"},
    {"name": "星币侍从", "upright": "学习、踏实、机会、认真", "reversed": "懒散、目光短浅、粗心"},
    {"name": "星币骑士", "upright": "稳重、勤奋、务实、耐心", "reversed": "死板、固执、缺乏激情"},
    {"name": "星币王后", "upright": "温柔、务实、富足、可靠", "reversed": "物质、冷漠、缺乏安全感"},
    {"name": "星币国王", "upright": "成功、财富、稳重、可靠", "reversed": "贪婪、固执、工作狂"},
]

# ═══════════════════════════════════════
# 图片映射
# ═══════════════════════════════════════

# 代码牌名 → 图片文件名关键词的额外映射（处理特殊异名）
_NAME_OVERRIDES = {
    "0 愚人": "0.愚人",
    "9 隐者": "9.隐士",
}

_CJK_NUMS = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
             "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"}

_SUITS = ["宝剑", "权杖", "圣杯", "星币"]

_SPECIAL_MAP = {
    "一": "王牌",   # 宝剑一 → 宝剑王牌
    "王后": "女王",  # 宝剑王后 → 宝剑女王
    "侍从": "侍者",  # 宝剑侍从 → 宝剑侍者
}


def _build_image_cache(images_dir: str) -> dict:
    """扫描 tarot_images 目录，返回 {无扩展名文件名: 完整路径}"""
    cache = {}
    if not os.path.isdir(images_dir):
        return cache
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
        for fpath in glob.glob(os.path.join(images_dir, ext)):
            stem = os.path.splitext(os.path.basename(fpath))[0]
            cache[stem] = fpath
    return cache


# 模块级缓存（首次 import 时构建）
_IMAGE_CACHE = _build_image_cache(os.path.join(os.path.dirname(__file__), "tarot_images"))


def find_image(card_name: str) -> str | None:
    """根据代码牌名查找 tarot_images 中的图片路径，找不到返回 None"""

    # 1) 手动覆盖
    if card_name in _NAME_OVERRIDES:
        key = _NAME_OVERRIDES[card_name]
        if key in _IMAGE_CACHE:
            return _IMAGE_CACHE[key]

    # 2) 大阿卡纳："数字 名称" → 尝试 "数字.名称"
    major = re.match(r'^(\d+)\s+(.+)$', card_name)
    if major:
        num, arcana = major.group(1), major.group(2)
        # 直接尝试
        for cand in (f"{num}.{arcana}", f"{num}{arcana}"):
            if cand in _IMAGE_CACHE:
                return _IMAGE_CACHE[cand]
        # 前缀匹配 (处理 "9 隐者"→"9.隐士")
        for stem, fpath in _IMAGE_CACHE.items():
            if stem.startswith(f"{num}.") or stem == num:
                return fpath
        return None

    # 3) 小阿卡纳："花色+后缀"
    for suit in _SUITS:
        if card_name.startswith(suit):
            rest = card_name[len(suit):]
            candidates = [f"{suit}{rest}"]

            # 中文数字映射
            if rest in _CJK_NUMS:
                candidates.append(f"{suit}{_CJK_NUMS[rest]}")
            # 特殊映射
            if rest in _SPECIAL_MAP:
                candidates.append(f"{suit}{_SPECIAL_MAP[rest]}")
            # 额外："王后"也试"女王"，"侍从"也试"侍者"
            if rest == "王后":
                candidates.append(f"{suit}女王")
            if rest == "侍从":
                candidates.append(f"{suit}侍者")
            # "一" → "王牌"
            if rest == "一":
                candidates.append(f"{suit}王牌")

            for cand in candidates:
                if cand in _IMAGE_CACHE:
                    return _IMAGE_CACHE[cand]

            # 模糊匹配（花色前缀 + 数字/关键词包含）
            needle = _CJK_NUMS.get(rest, rest)
            for stem, fpath in _IMAGE_CACHE.items():
                if stem.startswith(suit) and needle in stem:
                    return fpath
            return None

    return None


# ═══════════════════════════════════════
# API Key（复用 ~/.deepseek/config.toml 或环境变量）
# ═══════════════════════════════════════

def _get_api_key() -> str | None:
    """获取 DeepSeek API Key"""
    # 1) Streamlit Cloud Secrets
    try:
        import streamlit as st
        key = st.secrets.get("DEEPSEEK_API_KEY") or st.secrets.get("DEEPSEEK_KEY")
        if key:
            return key
    except Exception:
        pass
    # 2) 环境变量
    for env_name in ("DEEPSEEK_API_KEY", "DEEPSEEK_KEY", "OPENAI_API_KEY"):
        key = os.environ.get(env_name)
        if key:
            return key
    config_paths = [
        os.path.expanduser("~/.deepseek/config.toml"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.toml"),
    ]
    for cp in config_paths:
        if os.path.exists(cp):
            try:
                with open(cp, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if "=" in line and not line.startswith("#"):
                            k, v = line.split("=", 1)
                            k = k.strip().strip('"').strip("'").lower()
                            if k in ("api_key", "apikey", "key"):
                                return v.strip().strip('"').strip("'")
            except Exception:
                pass
    return None


# ═══════════════════════════════════════
# AI 深度解读
# ═══════════════════════════════════════

def ai_interpret(question: str, spread_name: str, cards_info: list) -> str | None:
    """调用 DeepSeek API，根据用户问题和抽牌结果生成个性化解读"""
    api_key = _get_api_key()
    if not api_key:
        return None

    # 构建 prompt
    card_lines = []
    for c in cards_info:
        pos_text = "正位" if c["is_upright"] else "逆位"
        meaning = c["card"]["upright"] if c["is_upright"] else c["card"]["reversed"]
        card_lines.append(f"- 「{c['position']}」：{c['card']['name']}（{pos_text}）\n  传统含义：{meaning}")

    prompt = f"""你是一位资深塔罗牌解读师，语气温柔、有洞察力，像一位懂你的朋友。

用户的问题：{question}
使用的牌阵：{spread_name}

抽牌结果：
{chr(10).join(card_lines)}

请结合用户的具体问题，为每张牌做深度解读，最后给出综合建议。
要求：
- 每张牌解读 2-3 句话，与用户的问题紧密关联，不要泛泛而谈
- 语气温暖、给人力量和方向
- 综合建议给出 1-2 条实际行动方向
- 直接输出解读内容，不要带"好的，我来为你解读"之类的开场白
- 用自然的分段格式，每张牌的解读用牌名加粗开头"""

    body = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是资深塔罗牌解读师，回复温暖有洞察力。"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.8,
        "max_tokens": 1200,
    }

    try:
        req = urllib.request.Request(
            "https://api.deepseek.com/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"❌ AI 解读失败：{e}"


# ═══════════════════════════════════════
# CSS 样式（移动端优先）
# ═══════════════════════════════════════

CSS = """
<style>
/* ═══ 全局 ═══ */
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&display=swap');

* {
    font-family: "PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", "Noto Sans SC", sans-serif;
}
.main .block-container { padding-top: 0.5rem; padding-bottom: 2rem; }
h1 {
    text-align: center;
    font-size: 2rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.05em;
    margin-bottom: 0.8rem !important;
}

/* ═══ 副标题 ═══ */
.subtitle {
    text-align: center;
    color: #9ca3af;
    font-size: 0.9rem;
    margin-bottom: 1.5rem;
}

/* ═══ 问题输入框 ═══ */
div[data-testid="stTextInput"] label {
    font-size: 1rem !important;
    font-weight: 600 !important;
    color: #4a044e !important;
    text-align: center !important;
    display: block !important;
}
div[data-testid="stTextInput"] input {
    font-size: 1.05rem !important;
    padding: 0.8rem 1.2rem !important;
    border-radius: 14px !important;
    border: 2px solid #e9d5ff !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #a855f7 !important;
    box-shadow: 0 0 0 3px rgba(168,85,247,0.15) !important;
}

/* ═══ 牌阵 radio ═══ */
div[data-testid="stRadio"] {
    margin-top: -1.2rem !important;
}
div[data-testid="stRadio"] > div:last-child {
    justify-content: center !important;
    gap: 0.5rem !important;
}
div[data-testid="stRadio"] label {
    font-size: 1.1rem !important;
    padding: 0.5rem 1.2rem !important;
    font-weight: 500 !important;
    min-width: 6rem;
    text-align: center;
}

/* ═══ 抽牌按钮 ═══ */
div[data-testid="stButton"] button {
    font-size: 1.3rem !important; font-weight: 700 !important;
    letter-spacing: 0.1em;
    border-radius: 16px !important; padding: 0.9rem 1.5rem !important;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important; border: none !important;
    transition: transform 0.15s, box-shadow 0.15s;
    box-shadow: 0 4px 14px rgba(102,126,234,0.4);
}
div[data-testid="stButton"] button:hover {
    box-shadow: 0 6px 20px rgba(102,126,234,0.55);
}
div[data-testid="stButton"] button:active {
    transform: scale(0.96);
}

/* ═══ 晃动动画 ═══ */
@keyframes shake {
    0%,100% { transform: rotate(0deg); }
    10% { transform: rotate(-4deg); }
    20% { transform: rotate(4deg); }
    30% { transform: rotate(-4deg); }
    40% { transform: rotate(3deg); }
    50% { transform: rotate(-2deg); }
    60% { transform: rotate(2deg); }
    70% { transform: rotate(0deg); }
}

/* ═══ 淡入上滑 ═══ */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(30px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ═══ 翻转模拟（缩放翻转） ═══ */
@keyframes flipIn {
    0%   { opacity: 0; transform: perspective(600px) rotateY(90deg) scale(0.8); }
    60%  { opacity: 1; transform: perspective(600px) rotateY(-10deg) scale(1.02); }
    100% { opacity: 1; transform: perspective(600px) rotateY(0deg) scale(1); }
}

/* ═══ 卡片容器 ═══ */
.tarot-cards-wrapper {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    margin: 0 auto;
}
.tarot-card {
    background: linear-gradient(145deg, #fdf4ff 0%, #faf5ff 50%, #fff1f2 100%);
    border-radius: 20px;
    padding: 1rem;
    text-align: center;
    box-shadow: 0 2px 16px rgba(139,92,246,0.12);
    border: 1px solid rgba(139,92,246,0.08);
    opacity: 0;
    animation: flipIn 0.6s ease-out forwards;
}
.tarot-card:nth-child(1) { animation-delay: 0.05s; }
.tarot-card:nth-child(2) { animation-delay: 0.20s; }
.tarot-card:nth-child(3) { animation-delay: 0.35s; }
.tarot-card:nth-child(4) { animation-delay: 0.50s; }
.tarot-card:nth-child(5) { animation-delay: 0.65s; }

/* ═══ 卡片内图片 ═══ */
.tarot-card-img {
    display: block;
    margin: 0 auto 0.5rem auto;
    border-radius: 14px;
    max-height: 680px;
    max-width: 100%;
    box-shadow: 0 2px 12px rgba(0,0,0,0.12);
}

/* ═══ 位置徽章 ═══ */
.position-badge {
    display: inline-block;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: #fff;
    padding: 5px 22px;
    border-radius: 20px;
    font-size: 0.95rem;
    font-weight: 700;
    margin-bottom: 0.8rem;
    letter-spacing: 0.08em;
}

/* ═══ 牌名 ═══ */
.tarot-card-name {
    font-size: 1.15rem;
    font-weight: 700;
    color: #3b0764;
    margin: 0.5rem 0;
    letter-spacing: 0.04em;
}

/* ═══ 正位/逆位标签 ═══ */
.tag-upright {
    display: inline-block;
    background: #dcfce7; color: #166534;
    padding: 4px 18px; border-radius: 12px;
    font-weight: 700; font-size: 0.9rem;
    margin: 0.4rem 0;
    letter-spacing: 0.04em;
}
.tag-reversed {
    display: inline-block;
    background: #fee2e2; color: #991b1b;
    padding: 4px 18px; border-radius: 12px;
    font-weight: 700; font-size: 0.9rem;
    margin: 0.4rem 0;
    letter-spacing: 0.04em;
}

/* ═══ 解读文字 ═══ */
.tarot-meaning {
    font-size: 1rem; line-height: 1.8;
    color: #4a044e;
    padding: 0.8rem 0.5rem;
    margin-top: 0.6rem;
    text-align: center;
}

/* ═══ AI 解读区 ═══ */
.ai-section {
    margin: 1.5rem auto;
    padding: 1.2rem 1.5rem;
    background: linear-gradient(135deg, #1e1b4b, #312e81);
    border-radius: 20px;
    color: #e0e7ff;
    font-size: 1rem; line-height: 1.9;
    font-weight: 400;
    animation: fadeInUp 0.8s ease-out 0.8s both;
}

/* ═══ 移动端 ═══ */
@media (max-width: 640px) {
    h1 { font-size: 1.4rem !important; }
    .tarot-card { padding: 0.8rem; border-radius: 16px; }
    .tarot-card-img { max-height: 180px; }
    .tarot-meaning { font-size: 0.95rem; }
}

/* ═══ 图片放大 lightbox ═══ */
.tarot-lightbox { display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.92); z-index:9999; justify-content:center; align-items:center; }
.tarot-lightbox.active { display:flex; }
.tarot-lightbox-img { max-width:92vw; max-height:92vh; border-radius:16px; box-shadow:0 0 60px rgba(139,92,246,0.3); cursor:grab; transform-origin:center center; transition: none; }
.tarot-lightbox-close { position:absolute; top:18px; right:36px; color:#fff; font-size:44px; cursor:pointer; z-index:10000; line-height:1; user-select:none; }
.tarot-card-img { cursor:pointer; transition: transform 0.2s; }
.tarot-card-img:hover { transform:scale(1.03); }
</style>
"""

LIGHTBOX_HTML = """<div id="tarot-lightbox" class="tarot-lightbox" onclick="this.classList.remove('active')"><span class="tarot-lightbox-close">&times;</span><img class="tarot-lightbox-img" id="tarot-lightbox-img"></div>
<script>
var lbImg = document.getElementById('tarot-lightbox-img');
var lbScale = 1, lbX = 0, lbY = 0, lbDragging = false, lbMoved = false, lbStartX, lbStartY, lbOrigX, lbOrigY;
function lbUpdate(){ lbImg.style.transform = 'translate('+lbX+'px,'+lbY+'px) scale('+lbScale+')'; }
function openLightbox(e,src){ e.stopPropagation(); lbScale=1; lbX=0; lbY=0; lbImg.src=src; lbUpdate(); document.getElementById('tarot-lightbox').classList.add('active'); }
lbImg.addEventListener('click',function(e){ e.stopPropagation(); });
lbImg.addEventListener('click',function(e){
    e.stopPropagation();
    if(lbMoved){ lbMoved=false; return; }
    if(lbScale>=3){ lbScale=1; }
    else{ lbScale=Math.min(5, lbScale*1.5); }
    lbX=0; lbY=0; lbUpdate();
});
lbImg.addEventListener('wheel',function(e){
    e.preventDefault(); e.stopPropagation();
    var r = e.deltaY < 0 ? 1.1 : 0.9;
    var ns = Math.min(5, Math.max(0.5, lbScale * r));
    lbScale = ns; lbUpdate();
});
lbImg.addEventListener('mousedown',function(e){
    e.preventDefault();
    lbMoved = false;
    lbDragging = true; lbStartX = e.clientX; lbStartY = e.clientY; lbOrigX = lbX; lbOrigY = lbY;
    lbImg.style.cursor = 'grabbing';
});
document.addEventListener('mousemove',function(e){
    if(!lbDragging) return;
    lbMoved = true;
    lbX = lbOrigX + (e.clientX - lbStartX);
    lbY = lbOrigY + (e.clientY - lbStartY);
    lbUpdate();
});
document.addEventListener('mouseup',function(){
    lbDragging = false; lbImg.style.cursor = 'grab';
});
lbImg.addEventListener('dblclick',function(e){
    e.stopPropagation(); lbScale=1; lbX=0; lbY=0; lbUpdate();
});
</script>"""


# ═══════════════════════════════════════
# 主程序
# ═══════════════════════════════════════

def main():
    st.markdown(CSS + LIGHTBOX_HTML, unsafe_allow_html=True)

    # ── 标题区 ──
    st.markdown('<h1 style="text-align:center">🔮 塔罗牌占卜</h1>', unsafe_allow_html=True)

    # ── 问题输入 ──
    question = st.text_input(
        "💬 你想问什么？（可选，输入后可使用 AI 深度解读）",
        placeholder="例如：我该不该换工作？明天的运气怎么样？",
        key="question_input",
    )

    # ── 牌阵选择 ──
    st.markdown('<p style="text-align:center;font-size:1rem;font-weight:600;color:#4a044e;margin:0 0 0 0">选择牌阵</p>', unsafe_allow_html=True)
    spread_type = st.radio(
        "",
        options=list(SPREADS.keys()),
        format_func=lambda x: SPREADS[x]["name"],
        horizontal=True,
        key="spread_select",
    )

    # ── 抽牌按钮 ──
    if st.button("✨ 开始抽牌", type="primary", use_container_width=True):
        # 洗牌晃动动画占位
        shake_html = """
        <div style="text-align:center;margin:1rem 0">
            <span style="display:inline-block;font-size:4rem;animation:shake 0.8s ease-in-out infinite">🃏</span>
            <p style="color:#764ba2;font-weight:bold;margin-top:0.3rem">正在洗牌……</p>
        </div>"""
        shake_ph = st.empty()
        shake_ph.markdown(shake_html, unsafe_allow_html=True)

        with st.spinner(""):
            time.sleep(1.5)
        shake_ph.empty()

        # 随机抽取（不重复）
        drawn = random.sample(TAROT_CARDS, spread_type)

        results = []
        for i, card in enumerate(drawn):
            is_upright = random.choice([True, False])
            img_path = find_image(card["name"])
            results.append({
                "card": card,
                "position": SPREADS[spread_type]["positions"][i],
                "is_upright": is_upright,
                "image_path": img_path,
            })

        st.session_state.results = results
        st.session_state.spread_type = spread_type
        st.session_state.question = question

        # 抽牌后自动触发 AI 解读（如果有问题且有 key）
        saved_q = question.strip()
        if saved_q and _get_api_key():
            with st.spinner("🤔 AI 正在结合你的问题深度解读中……"):
                spread_name = SPREADS[st.session_state.spread_type]["name"]
                ai_result = ai_interpret(saved_q, spread_name, results)
            st.session_state.ai_result = ai_result if ai_result else None
        else:
            st.session_state.ai_result = None

    # ── 结果展示 ──
    if "results" in st.session_state and st.session_state.results:
        st.divider()
        show_results(st.session_state.results)

        # 显示 AI 结果
        ai_result = st.session_state.get("ai_result")
        if ai_result:
            st.markdown(f'<div class="ai-section"><strong>🌟 AI 深度解读</strong><br><br>{ai_result}</div>', unsafe_allow_html=True)
        elif st.session_state.get("question", "").strip() and not _get_api_key():
            st.caption("💡 未检测到 DEEPSEEK_API_KEY。本地请设置系统环境变量后重启终端；Cloud 请在 Settings → Secrets 中添加。")


def _img_to_b64(img: Image.Image) -> str:
    """PIL Image → base64 data URI"""
    import io, base64
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def show_results(results: list):
    """用 HTML 渲染所有卡片（垂直布局、逐张翻转弹出）"""
    import base64, io

    cards_html = ""
    for i, r in enumerate(results):
        # 处理图片
        img_tag = ""
        if r["image_path"] and os.path.exists(r["image_path"]):
            img = Image.open(r["image_path"])
            # 限制高度
            w, h = img.size
            max_h = 680
            if h > max_h:
                ratio = max_h / h
                img = img.resize((int(w * ratio), max_h), Image.LANCZOS)
            if not r["is_upright"]:
                img = img.rotate(180)
            b64 = _img_to_b64(img)
            img_tag = f'<img class="tarot-card-img" src="data:image/png;base64,{b64}" alt="{r["card"]["name"]}" onclick="openLightbox(event,this.src)">'

        # 标签
        if r["is_upright"]:
            tag_html = '<span class="tag-upright">正位 ↑</span>'
        else:
            tag_html = '<span class="tag-reversed">逆位 ↓</span>'

        # 解读文字
        text = r["card"]["upright"] if r["is_upright"] else r["card"]["reversed"]

        cards_html += f"""
        <div class="tarot-card">
            <div class="position-badge">{r["position"]}</div>
            {img_tag}
            <div class="tarot-card-name">{r["card"]["name"]}</div>
            {tag_html}
            <div class="tarot-meaning">{text}</div>
        </div>"""

    html = f'<div class="tarot-cards-wrapper">{cards_html}</div>'
    st.markdown(html, unsafe_allow_html=True)


if __name__ == "__main__":
    main()