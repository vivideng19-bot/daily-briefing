"""
每日资讯简报 - GitHub Actions 云端版
每天北京时间 8:00 自动运行，推送到微信
"""

import requests
import feedparser
import os
from datetime import datetime

# ══════════════════════════════════════════════
# 配置（token从环境变量读取，安全）
# ══════════════════════════════════════════════

SERVERCHAN_KEY = os.environ.get("SERVERCHAN_KEY", "")

RSS_SOURCES = [
    {"name": "📈 财联社", "url": "https://www.cls.cn/rss", "max": 5},
    {"name": "🤖 量子位", "url": "https://www.qbitai.com/feed", "max": 4},
    {"name": "💡 36氪AI", "url": "https://36kr.com/feed", "max": 4},
    {"name": "🌍 Hacker News", "url": "https://hnrss.org/frontpage", "max": 3},
    {"name": "🧠 The Decoder", "url": "https://the-decoder.com/feed/", "max": 3},
    {"name": "🐱 猫笔刀", "url": "https://wechat2rss.xlab.app/feed/33d986064f59be5263de2ca822fb3e0bdd59eb81.xml", "max": 3},
    {"name": "🌏 大迁世界", "url": "https://blog.csdn.net/qq449245884/rss/list", "max": 3},
    {"name": "📖 阮一峰周刊", "url": "https://www.ruanyifeng.com/blog/atom.xml", "max": 3},
    {"name": "🛠️ Tw93潮流周刊", "url": "https://tw93.fun/feed.xml", "max": 3},
]

# ══════════════════════════════════════════════
# 抓取函数
# ══════════════════════════════════════════════

def fetch_rss(source):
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


def fetch_stock_hot():
    try:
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
    today = datetime.utcnow()
    date_str = today.strftime("%Y年%m月%d日")
    weekday = ["周一","周二","周三","周四","周五","周六","周日"][today.weekday()]

    lines = [f"# 📰 每日简报 {date_str} {weekday}\n"]

    lines.append("## 📊 A股热门")
    lines += fetch_stock_hot()
    lines.append("")

    for source in RSS_SOURCES:
        lines.append(f"## {source['name']}")
        items = fetch_rss(source)
        lines += items if items else ["- 暂无新内容"]
        lines.append("")

    lines.append("---")
    lines.append(f"*由 GitHub Actions 自动生成 · {today.strftime('%H:%M')} UTC*")
    return "\n".join(lines)


# ══════════════════════════════════════════════
# 推送到微信
# ══════════════════════════════════════════════

def send_to_wechat(title, content):
    url = f"https://sctapi.ftqq.com/{SERVERCHAN_KEY}.send"
    r = requests.post(url, data={"title": title, "desp": content}, timeout=10)
    result = r.json()
    if result.get("code") == 0:
        print("✅ 推送成功")
    else:
        print(f"⚠️ 推送异常：{result}")


# ══════════════════════════════════════════════
# 主程序
# ══════════════════════════════════════════════

if __name__ == "__main__":
    print("📡 抓取中...")
    report = build_report()
    print(report)
    today = datetime.utcnow().strftime("%m/%d")
    send_to_wechat(f"📰 每日简报 {today}", report)
