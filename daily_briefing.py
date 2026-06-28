"""
每日资讯简报 - 自动抓取 + 微信推送
来源：财联社、36氪、量子位、Hacker News、东方财富
推送：Server酱（微信通知）

用法：python3 daily_briefing.py
定时：crontab -e 加入 → 0 8 * * * python3 ~/Desktop/daily_briefing.py
依赖：pip3 install requests feedparser
"""

import requests
import feedparser
from datetime import datetime, timedelta
import time

# ══════════════════════════════════════════════
# 配置
# ══════════════════════════════════════════════

SERVERCHAN_KEY = "SCT371797Tb8JswMIh3zGanlYRjtLkoo7w"

# RSS 源配置
RSS_SOURCES = [
    {
        "name": "📈 财联社",
        "url": "https://www.cls.cn/rss",
        "max": 5,
    },
    {
        "name": "🤖 量子位",
        "url": "https://www.qbitai.com/feed",
        "max": 4,
    },
    {
        "name": "💡 36氪AI",
        "url": "https://36kr.com/feed",
        "max": 4,
    },
    {
        "name": "🌍 Hacker News",
        "url": "https://hnrss.org/frontpage",
        "max": 3,
    },
    {
        "name": "🧠 The Decoder",
        "url": "https://the-decoder.com/feed/",
        "max": 3,
    },
    # 微信公众号（via Wechat2RSS）
    {
        "name": "🐱 猫笔刀",
        "url": "https://wechat2rss.xlab.app/feed/33d986064f59be5263de2ca822fb3e0bdd59eb81.xml",
        "max": 3,
    },
    # 大迁世界 CSDN
    {
        "name": "🌏 大迁世界",
        "url": "https://blog.csdn.net/qq449245884/rss/list",
        "max": 3,
    },
    # 阮一峰科技周刊
    {
        "name": "📖 阮一峰周刊",
        "url": "https://www.ruanyifeng.com/blog/atom.xml",
        "max": 3,
    },
    # Tw93 潮流周刊
    {
        "name": "🛠️ Tw93潮流周刊",
        "url": "https://tw93.fun/feed.xml",
        "max": 3,
    },
]

# 雪球热帖（接口方式）
XUEQIU_URL = "https://stock.xueqiu.com/v5/stock/hot_stock/list.json?size=5&_type=10&type=10"

# 关键词过滤（有这些词的文章优先保留）
KEYWORDS = ["AI", "人工智能", "量化", "A股", "独立", "创业", "GPT", "Claude", "大模型", "出海"]

# ══════════════════════════════════════════════
# 抓取函数
# ══════════════════════════════════════════════

def fetch_rss(source):
    """抓取单个RSS源，返回文章列表"""
    try:
        feed = feedparser.parse(source["url"])
        entries = feed.entries[:source["max"]]
        items = []
        for e in entries:
            title = e.get("title", "").strip()
            link = e.get("link", "")
            if title:
                items.append(f"- [{title}]({link})")
        return items
    except Exception as ex:
        return [f"- ⚠️ 抓取失败：{ex}"]


def fetch_xueqiu():
    """抓取雪球热门股票讨论"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Cookie": "xq_a_token=placeholder"  # 雪球需要cookie，先占位
        }
        # 用东方财富热榜作为替代（更稳定）
        url = "https://push2.eastmoney.com/api/qt/clist/get?cb=&pn=1&pz=5&po=1&np=1&ut=&fltt=2&invt=2&fid=f3&fs=m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23&fields=f12,f14,f3,f2"
        r = requests.get(url, timeout=8)
        data = r.json()
        items = []
        for stock in data.get("data", {}).get("diff", [])[:5]:
            name = stock.get("f14", "")
            code = stock.get("f12", "")
            pct = stock.get("f3", 0)
            price = stock.get("f2", 0)
            arrow = "🔴" if pct > 0 else "🟢"
            items.append(f"- {arrow} {name}（{code}）现价 {price} 涨跌 {pct}%")
        return items
    except Exception as ex:
        return [f"- ⚠️ 抓取失败：{ex}"]


# ══════════════════════════════════════════════
# 组装简报
# ══════════════════════════════════════════════

def build_report():
    today = datetime.now().strftime("%Y年%m月%d日")
    weekday = ["周一","周二","周三","周四","周五","周六","周日"][datetime.now().weekday()]
    
    lines = []
    lines.append(f"# 📰 每日简报 {today} {weekday}\n")

    # A股热榜
    lines.append("## 📊 A股热门")
    lines += fetch_xueqiu()
    lines.append("")

    # RSS 各源
    for source in RSS_SOURCES:
        lines.append(f"## {source['name']}")
        items = fetch_rss(source)
        if items:
            lines += items
        else:
            lines.append("- 暂无新内容")
        lines.append("")

    lines.append("---")
    lines.append(f"*由 daily_briefing.py 自动生成 · {datetime.now().strftime('%H:%M')}*")

    return "\n".join(lines)


# ══════════════════════════════════════════════
# 推送到微信
# ══════════════════════════════════════════════

def send_to_wechat(title, content):
    url = f"https://sctapi.ftqq.com/{SERVERCHAN_KEY}.send"
    payload = {
        "title": title,
        "desp": content,
    }
    try:
        r = requests.post(url, data=payload, timeout=10)
        result = r.json()
        if result.get("code") == 0:
            print("✅ 推送成功！去微信查收吧")
        else:
            print(f"⚠️ 推送返回异常：{result}")
    except Exception as ex:
        print(f"❌ 推送失败：{ex}")


# ══════════════════════════════════════════════
# 主程序
# ══════════════════════════════════════════════

if __name__ == "__main__":
    print("📡 正在抓取各资讯源...")
    report = build_report()
    
    # 本地预览
    print("\n" + "="*50)
    print(report)
    print("="*50 + "\n")
    
    # 推送微信
    today = datetime.now().strftime("%m/%d")
    send_to_wechat(f"📰 每日简报 {today}", report)
