"""4단계: 카드 HTML 을 만들고 Edge 헤드리스로 1080×1350 PNG 로 찍는다."""
import os
import pathlib
import struct
import subprocess
import tempfile
from html import escape

W, H = 1080, 1350

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

CSS = """
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css');
:root{--bg:#F2EFE7;--ink:#131313;--muted:#77726A;--line:#DAD5C8;--acc:#D6FF3D;--hot:#FF4F2E;--card:#FFFFFF}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:Pretendard,'Noto Sans KR','Malgun Gothic',sans-serif;background:var(--bg);color:var(--ink);
     letter-spacing:-0.025em;word-break:keep-all;-webkit-font-smoothing:antialiased}
.slide{position:relative;width:1080px;height:1350px;padding:84px 84px 72px;display:flex;flex-direction:column;overflow:hidden}
.dark{background:#121212;color:var(--bg)}
.top{display:flex;justify-content:space-between;align-items:center;font-size:24px;font-weight:700;letter-spacing:.08em}
.brand{display:flex;gap:14px;align-items:center}
.dot{width:16px;height:16px;border-radius:50%;background:var(--acc);box-shadow:0 0 0 6px rgba(214,255,61,.28)}
.dark .muted,.muted{color:var(--muted)}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-size:22px;color:var(--muted)}
.sample{position:absolute;top:30px;left:50%;transform:translateX(-50%);background:var(--hot);color:#fff;
        font-size:22px;font-weight:800;padding:8px 22px;border-radius:999px;letter-spacing:.04em;z-index:9}
/* cover */
.rings{position:absolute;right:-300px;top:-60px;opacity:.9;z-index:0}
.top,.kicker,.cover-title,.cover-sub,.chips,.foot{position:relative;z-index:1}
.dark .top .muted{background:#121212;padding:4px 0 4px 14px}
.kicker{display:inline-block;align-self:flex-start;background:var(--acc);color:var(--ink);font-weight:800;font-size:26px;
        padding:12px 24px;border-radius:999px;margin-top:380px;letter-spacing:.02em}
.cover-title{font-size:118px;line-height:1.08;font-weight:800;margin-top:40px;letter-spacing:-0.045em}
.cover-sub{font-size:36px;margin-top:34px;color:#CFCBC1;font-weight:500}
.chips{display:flex;flex-wrap:wrap;gap:14px;margin-top:56px}
.chip{border:2px solid #3A3A3A;border-radius:999px;padding:12px 26px;font-size:28px;font-weight:600}
.chip b{color:var(--acc);margin-right:10px}
.swipe{color:var(--acc);font-weight:700;font-size:26px}
/* item */
.rankrow{display:flex;justify-content:space-between;align-items:center;margin-top:56px}
.rank{font-size:30px;font-weight:800;letter-spacing:.04em}
.badge{background:var(--ink);color:var(--acc);font-weight:800;font-size:30px;padding:12px 26px;border-radius:999px}
.kw{font-size:104px;font-weight:800;line-height:1.05;margin-top:22px;letter-spacing:-0.05em}
.headline{font-size:38px;font-weight:600;margin-top:16px}
.why{font-size:28px;line-height:1.5;color:#3E3B36;margin-top:14px}
.spark{background:var(--card);border-radius:28px;padding:26px 30px 18px;margin-top:34px}
.spark-label{display:flex;justify-content:space-between;font-size:20px;color:var(--muted);font-weight:600}
.price{background:var(--ink);color:var(--bg);border-radius:28px;padding:32px 34px;margin-top:24px}
.price-head{display:flex;justify-content:space-between;align-items:flex-end}
.price-low{font-size:22px;color:#A9A59C;font-weight:600}
.price-low strong{display:block;font-size:68px;color:var(--acc);font-weight:800;letter-spacing:-0.04em;margin-top:4px}
.save{text-align:right;font-size:22px;color:#A9A59C}
.save strong{display:block;color:#fff;font-size:34px;font-weight:800;margin-top:4px}
.offers{margin-top:22px;border-top:1px solid #333}
.offer{display:flex;justify-content:space-between;gap:24px;padding:14px 0;border-bottom:1px solid #2A2A2A;font-size:24px}
.offer .mall{font-weight:700;white-space:nowrap}
.offer .t{flex:1;color:#8F8B83;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.offer .p{font-weight:700;white-space:nowrap}
.offer .off{color:var(--hot);font-weight:800;white-space:nowrap}
.tip{margin-top:22px;font-size:26px;line-height:1.45;display:flex;gap:16px}
.tip b{background:var(--acc);padding:2px 12px;border-radius:8px;font-size:20px;height:fit-content;margin-top:4px;letter-spacing:.06em}
/* summary */
.sum-title{font-size:76px;font-weight:800;line-height:1.12;margin-top:70px;letter-spacing:-0.045em}
.rows{margin-top:56px;border-top:3px solid var(--ink)}
.row{display:grid;grid-template-columns:70px 1fr 200px 230px;align-items:center;padding:30px 0;border-bottom:1px solid var(--line);font-size:32px}
.row .n{font-weight:800;color:var(--muted)}
.row .k{font-weight:800;font-size:40px}
.row .g{font-weight:800;color:var(--hot)}
.row .lp{text-align:right;font-weight:700}
.row.h{font-size:20px;color:var(--muted);font-weight:700;padding:18px 0;letter-spacing:.04em}
/* outro */
.out-title{font-size:92px;font-weight:800;line-height:1.1;margin-top:300px;letter-spacing:-0.045em}
.out-title em{font-style:normal;background:var(--acc);color:var(--ink);padding:0 12px}
.out-sub{font-size:34px;margin-top:36px;color:#CFCBC1;line-height:1.5}
.src{margin-top:auto;font-size:21px;line-height:1.7;color:#8F8B83;border-top:1px solid #333;padding-top:26px}
"""


def won(n):
    return f"{n:,}원"


def sparkline(series, w=852, h=150):
    top = max(series) or 1
    n = len(series)
    pts = [(14 + i * (w - 28) / (n - 1), h - 14 - (v / top) * (h - 40)) for i, v in enumerate(series)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"14,{h} " + line + f" {w - 14},{h}"
    lx, ly = pts[-1]
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<polygon points="{area}" fill="#D6FF3D" opacity=".45"/>'
            f'<polyline points="{line}" fill="none" stroke="#131313" stroke-width="5" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="12" fill="#D6FF3D" stroke="#131313" stroke-width="5"/></svg>')


def rings():
    circles = "".join(f'<circle cx="420" cy="420" r="{r}" fill="none" stroke="#D6FF3D" '
                      f'stroke-opacity="{o}" stroke-width="2"/>'
                      for r, o in ((120, .9), (220, .6), (320, .4), (410, .25)))
    sweep = ('<path d="M420 420 L420 0 A420 420 0 0 1 783 210 Z" fill="url(#g)"/>'
             '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
             '<stop offset="0" stop-color="#D6FF3D" stop-opacity=".35"/>'
             '<stop offset="1" stop-color="#D6FF3D" stop-opacity="0"/></linearGradient></defs>')
    blip = '<circle cx="560" cy="250" r="12" fill="#D6FF3D"/>'
    return f'<svg class="rings" width="840" height="840">{sweep}{circles}{blip}</svg>'


def _page(body, cls="", sample=False):
    tag = '<div class="sample">SAMPLE · 실제 데이터 아님</div>' if sample else ""
    return (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body><div class="slide {cls}">{tag}{body}</div></body></html>')


def _top(page, total, brand="SALE RADAR"):
    return (f'<div class="top"><div class="brand"><span class="dot"></span>{brand}</div>'
            f'<div class="muted">{page:02d} / {total:02d}</div></div>')


def build_slides(ctx):
    """ctx: week_label, items(트렌드+가격), copy(AI 문구), sample, checked_at, data_range"""
    items, copy = ctx["items"], ctx["copy"]
    total = len(items) + 3
    sample = ctx.get("sample", False)
    slides = []

    title = escape(copy["cover_title"]).replace("\\n", "<br>").replace("\n", "<br>")
    chips = "".join(f'<span class="chip"><b>{i + 1:02d}</b>{escape(it["keyword"])}</span>'
                    for i, it in enumerate(items))
    slides.append(_page(
        rings() + _top(1, total)
        + f'<div class="kicker">WEEKLY SALE RADAR · {escape(ctx["week_label"])}</div>'
        + f'<h1 class="cover-title">{title}</h1>'
        + f'<p class="cover-sub">{escape(copy["cover_sub"])}</p>'
        + f'<div class="chips">{chips}</div>'
        + '<div class="foot"><span>20대 검색 데이터 × 최저가 비교</span><span class="swipe">넘겨서 확인 →</span></div>',
        "dark", sample))

    by_kw = {c["keyword"]: c for c in copy["items"]}
    for idx, it in enumerate(items):
        c = by_kw.get(it["keyword"]) or copy["items"][idx]
        o = it["offers"]
        offers = "".join(
            f'<div class="offer"><span class="mall">{escape(p["mall"][:12])}</span>'
            f'<span class="t">{escape(p["title"])}</span>'
            + (f'<span class="off">−{p["discount"]}%</span>' if p.get("discount") else "")
            + f'<span class="p">{won(p["price"])}</span></div>'
            for p in o["picks"])
        if o.get("best_discount"):
            save = f'<div class="save">정가 대비 최대<strong>−{o["best_discount"]}%</strong></div>'
        elif o.get("gap_pct"):
            save = (f'<div class="save">{o["n"]}곳 비교하면<strong>{won(o["highest"] - o["lowest"])} 차이</strong>'
                    '</div>')
        else:
            save = ""
        slides.append(_page(
            _top(idx + 2, total)
            + f'<div class="rankrow"><span class="rank">RADAR {idx + 1:02d}</span>'
            + f'<span class="badge">검색 ▲ {round(it["growth"])}%</span></div>'
            + f'<h2 class="kw">{escape(it["keyword"])}</h2>'
            + f'<p class="headline">{escape(c["headline"])}</p>'
            + f'<p class="why">{escape(c["why"])}</p>'
            + '<div class="spark"><div class="spark-label"><span>20대 검색 추이 · 최근 '
            + f'{len(it["series"])}주</span><span>네이버 데이터랩</span></div>{sparkline(it["series"])}</div>'
            + '<div class="price"><div class="price-head">'
            + f'<div class="price-low">지금 최저가<strong>{won(o["lowest"])}</strong></div>{save}</div>'
            + f'<div class="offers">{offers}</div></div>'
            + f'<div class="tip"><b>TIP</b><span>{escape(c["tip"])}</span></div>'
            + f'<div class="foot"><span>판매처 {o["n"]}곳 직접 확인 · {escape(o["checked_at"])} 기준</span>'
            + '<span>가격은 변동될 수 있어요</span></div>',
            "", sample))

    rows = "".join(
        f'<div class="row"><span class="n">{i + 1:02d}</span><span class="k">{escape(it["keyword"])}</span>'
        f'<span class="g">▲ {round(it["growth"])}%</span><span class="lp">{won(it["offers"]["lowest"])}~</span></div>'
        for i, it in enumerate(items))
    slides.append(_page(
        _top(total - 1, total)
        + '<h2 class="sum-title">이번 주<br>레이더 한눈에</h2>'
        + '<div class="rows"><div class="row h"><span>#</span><span>아이템</span>'
        + '<span>검색 증가</span><span style="text-align:right">최저가</span></div>'
        + rows + '</div>'
        + '<div class="foot"><span>검색 증가 = 지난주 vs 직전 3주 평균</span><span>저장해두고 비교하기</span></div>',
        "", sample))

    s, e = ctx["data_range"]
    slides.append(_page(
        _top(total, total)
        + '<h2 class="out-title">결제 전에<br><em>한 번 더</em> 비교</h2>'
        + '<p class="out-sub">매주 월요일, 20대가 찾기 시작한 아이템과<br>지금 가장 싼 곳을 알려드려요.</p>'
        + f'<div class="src">{"[샘플] 아래 출처 형식만 예시이며 수치는 가짜입니다<br>" if sample else ""}'
        + f'출처 · 검색 추이: 네이버 데이터랩 쇼핑인사이트 (20대, {s}~{e})<br>'
        + f'가격: 각 판매처 상품 페이지 직접 확인, {escape(ctx["checked_at"])} 기준 · 가격·재고는 판매처 사정으로 바뀔 수 있어요</div>',
        "dark", sample))
    return slides


def _browser():
    path = os.environ.get("BROWSER_PATH")
    if path and pathlib.Path(path).exists():
        return path
    for p in BROWSERS:
        if pathlib.Path(p).exists():
            return p
    raise RuntimeError("Edge/Chrome 을 찾지 못했습니다. .env 에 BROWSER_PATH 를 지정하세요")


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def render(slides, out_dir):
    """슬라이드 HTML 을 저장하고 PNG 로 찍는다. 생성된 PNG 경로 목록 반환."""
    out_dir = pathlib.Path(out_dir)
    html_dir = out_dir / "html"
    html_dir.mkdir(parents=True, exist_ok=True)
    browser = _browser()
    pngs = []
    for i, page in enumerate(slides, 1):
        html_path = html_dir / f"{i:02d}.html"
        html_path.write_text(page, encoding="utf-8")
        png_path = out_dir / f"{i:02d}.png"
        # 10/18: Edge 가 가끔 응답 없이 멈춤(90초 초과) → 새 프로필로 한 번 더 시도
        for attempt in (1, 2):
            try:
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                    "--no-first-run", "--no-default-browser-check",
                                    f"--user-data-dir={profile}", f"--window-size={W},{H}",
                                    "--force-device-scale-factor=1", "--virtual-time-budget=5000",
                                    f"--screenshot={png_path}", html_path.as_uri()],
                                   check=True, capture_output=True, timeout=60)
                break
            except subprocess.TimeoutExpired:
                if attempt == 2:
                    raise RuntimeError(f"{png_path.name}: Edge 가 두 번 연속 응답하지 않음") from None
        if png_size(png_path) != (W, H):
            raise RuntimeError(f"{png_path.name} 크기 {png_size(png_path)} != {(W, H)}")
        pngs.append(png_path)
    return pngs
