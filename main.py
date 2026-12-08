from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import random
from datetime import datetime, timedelta

app = FastAPI(title="足球智能预测 V1")

# 简单内存数据（后续可换成真实数据库）
sample_matches = [
    {"id": 1, "league": "英超", "home": "曼城", "away": "利物浦", "date": "2026-12-10 03:00", "status": "未开始"},
    {"id": 2, "league": "西甲", "home": "皇马", "away": "巴萨", "date": "2026-12-11 04:00", "status": "未开始"},
    {"id": 3, "league": "意甲", "home": "国米", "away": "AC米兰", "date": "2026-12-09 03:45", "status": "未开始"},
    {"id": 4, "league": "德甲", "home": "拜仁", "away": "多特", "date": "2026-12-12 02:30", "status": "未开始"},
    {"id": 5, "league": "法甲", "home": "巴黎", "away": "马赛", "date": "2026-12-10 04:00", "status": "未开始"},
]

def simple_predict(home, away):
    """最简单的预测逻辑（后续会替换成真正的Elo+泊松）"""
    # 随机但偏向主队的简单概率（仅作演示）
    home_win = round(random.uniform(0.38, 0.55), 3)
    draw = round(random.uniform(0.22, 0.30), 3)
    away_win = round(1 - home_win - draw, 3)
    
    # 0:0 1:1 2:2 简单频率模拟
    score_00 = round(random.uniform(0.06, 0.10), 3)
    score_11 = round(random.uniform(0.09, 0.13), 3)
    score_22 = round(random.uniform(0.04, 0.07), 3)
    
    return {
        "home_win": home_win,
        "draw": draw,
        "away_win": away_win,
        "score_0_0": score_00,
        "score_1_1": score_11,
        "score_2_2": score_22,
        "most_likely": "1-1" if score_11 > 0.11 else "1-0"
    }

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
        <title>足球智能预测 V1</title>
        <style>
            body { font-family: -apple-system, sans-serif; margin: 0; padding: 12px; background: #0f172a; color: #e2e8f0; }
            h1 { font-size: 1.4rem; margin-bottom: 8px; }
            .card { background: #1e293b; border-radius: 12px; padding: 14px; margin-bottom: 12px; }
            .league { font-size: 0.75rem; color: #94a3b8; }
            .teams { font-size: 1.1rem; font-weight: 600; margin: 6px 0; }
            .date { font-size: 0.8rem; color: #64748b; }
            a { color: #38bdf8; text-decoration: none; display: block; }
            .btn { display: inline-block; background: #2563eb; color: white; padding: 8px 16px; border-radius: 8px; margin-top: 8px; font-size: 0.9rem; }
        </style>
    </head>
    <body>
        <h1>⚽ 足球智能预测 V1</h1>
        <p style="color:#94a3b8; font-size:0.9rem;">个人使用 · 手机优化 · 基础版本</p>
    """
    
    for m in sample_matches:
        html += f"""
        <a href="/match/{m['id']}">
            <div class="card">
                <div class="league">{m['league']}</div>
                <div class="teams">{m['home']} vs {m['away']}</div>
                <div class="date">{m['date']}</div>
            </div>
        </a>
        """
    
    html += """
        <p style="text-align:center; color:#64748b; font-size:0.8rem; margin-top:30px;">
            V1.0 基础版 · 后续将加入真实历史数据与半全场模型
        </p>
    </body>
    </html>
    """
    return HTMLResponse(html)

@app.get("/match/{match_id}", response_class=HTMLResponse)
async def match_detail(match_id: int):
    m = next((x for x in sample_matches if x["id"] == match_id), None)
    if not m:
        return HTMLResponse("<h3>比赛不存在</h3>")
    
    pred = simple_predict(m["home"], m["away"])
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
        <title>{m['home']} vs {m['away']}</title>
        <style>
            body {{ font-family: -apple-system, sans-serif; margin: 0; padding: 12px; background: #0f172a; color: #e2e8f0; }}
            .card {{ background: #1e293b; border-radius: 12px; padding: 16px; margin-bottom: 14px; }}
            h2 {{ margin: 0 0 8px 0; font-size: 1.3rem; }}
            .prob {{ display: flex; justify-content: space-between; margin: 8px 0; font-size: 1rem; }}
            .label {{ color: #94a3b8; }}
            .back {{ color: #38bdf8; text-decoration: none; display: inline-block; margin-bottom: 16px; }}
        </style>
    </head>
    <body>
        <a href="/" class="back">← 返回列表</a>
        <div class="card">
            <div style="color:#94a3b8; font-size:0.8rem;">{m['league']}</div>
            <h2>{m['home']} vs {m['away']}</h2>
            <div style="color:#64748b; font-size:0.85rem;">{m['date']}</div>
        </div>
        
        <div class="card">
            <h3 style="margin-top:0;">胜平负概率</h3>
            <div class="prob"><span class="label">主胜</span> <strong>{pred['home_win']*100:.1f}%</strong></div>
            <div class="prob"><span class="label">平局</span> <strong>{pred['draw']*100:.1f}%</strong></div>
            <div class="prob"><span class="label">客胜</span> <strong>{pred['away_win']*100:.1f}%</strong></div>
        </div>
        
        <div class="card">
            <h3 style="margin-top:0;">重点比分概率</h3>
            <div class="prob"><span class="label">0:0</span> <strong>{pred['score_0_0']*100:.1f}%</strong></div>
            <div class="prob"><span class="label">1:1</span> <strong>{pred['score_1_1']*100:.1f}%</strong></div>
            <div class="prob"><span class="label">2:2</span> <strong>{pred['score_2_2']*100:.1f}%</strong></div>
            <div style="margin-top:10px; color:#94a3b8; font-size:0.85rem;">当前最可能比分倾向：{pred['most_likely']}</div>
        </div>
        
        <p style="text-align:center; color:#475569; font-size:0.8rem;">
            当前为演示预测逻辑<br>下一阶段将接入真实历史数据与半全场模型
        </p>
    </body>
    </html>
    """
    return HTMLResponse(html)

@app.get("/api/health")
def health():
    return {"status": "ok", "time": datetime.now().isoformat()}
