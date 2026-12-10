# -*- coding: utf-8 -*-
"""从 herolist.json 生成单页抽签工具 index.html（数据内嵌，过滤特殊英雄）。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "herolist.json")
OUT = os.path.join(HERE, "index.html")

with open(SRC, "r", encoding="utf-8") as f:
    raw = json.load(f)


def should_keep(h):
    if h.get("isLimitHero") is True:   # 体验服/特殊英雄
        return False
    if h.get("new_type") == 1:         # 非正式服英雄
        return False
    return True


# 官方 roles 个别条目与英雄实际定位矛盾，这里做人工修正：
#   547 卢雅那：官方写 5(游走)，实际是射手/发育路
#   138 王维：  官方写 2(打野)，实际是法师/中路
ROLE_OVERRIDE = {
    547: "4",
    138: "3",
}


kept = [h for h in raw if should_keep(h)]
removed = [h for h in raw if not should_keep(h)]

print(f"原始 {len(raw)} 个条目，保留 {len(kept)} 个，过滤 {len(removed)} 个。")

# 逐行生成数据，方便用户后续修改（roles 用于分路筛选）
lines = []
for h in kept:
    ename = h["ename"]
    cname = json.dumps(h["cname"], ensure_ascii=False)
    title = json.dumps(h.get("title", ""), ensure_ascii=False)
    roles = json.dumps(ROLE_OVERRIDE.get(ename, h.get("roles", "")), ensure_ascii=False)
    lines.append(f'    {{ "ename": {ename}, "cname": {cname}, "title": {title}, "roles": {roles} }}')
data_str = "[\n" + ",\n".join(lines) + "\n  ]"

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>王者荣耀 · 英雄抽签</title>
  <style>
    /* ===== 全局配色（想换主题改这里） ===== */
    :root {
      --gold: #e8b34b;        /* 主金色 */
      --gold-dark: #c9972f;   /* 金色暗部 */
      --bg-1: #0b1a2a;        /* 背景深蓝 */
      --bg-2: #16324a;
      --card: #122336;        /* 卡片背景 */
      --text: #eef3f8;        /* 主文字 */
      --muted: #8fa3b5;       /* 次要灰色文字 */
    }

    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
      min-height: 100vh;
      display: flex;
      align-items: flex-start;
      justify-content: center;
      padding: 28px 14px 40px;
      color: var(--text);
      background: radial-gradient(1100px 700px at 50% -10%, var(--bg-2) 0%, var(--bg-1) 55%);
    }

    .app { width: 100%; max-width: 420px; text-align: center; }

    .app h1 { font-size: 22px; font-weight: 700; letter-spacing: 2px; color: var(--gold); margin-bottom: 6px; }
    .app .sub { font-size: 13px; color: var(--muted); margin-bottom: 18px; }

    /* ===== 选择器面板 ===== */
    .panel {
      background: linear-gradient(180deg, #172b40, var(--card));
      border: 1px solid rgba(232, 179, 75, .2);
      border-radius: 18px;
      padding: 16px 14px;
      box-shadow: 0 12px 30px rgba(0, 0, 0, .35);
      margin-bottom: 16px;
      text-align: left;
    }
    .group + .group { margin-top: 14px; }
    .group-label { font-size: 12px; color: var(--muted); letter-spacing: 1px; margin-bottom: 8px; }
    .chips { display: flex; flex-wrap: wrap; gap: 8px; }

    .chip {
      padding: 8px 14px;
      border-radius: 999px;
      border: 1px solid rgba(255, 255, 255, .18);
      background: rgba(255, 255, 255, .04);
      color: var(--muted);
      font-size: 14px;
      line-height: 1;
      cursor: pointer;
      transition: all .15s ease;
    }
    .chip:active { transform: scale(.96); }
    .chip.active {
      color: #1a1205;
      background: linear-gradient(180deg, #ffd98a, var(--gold));
      border-color: transparent;
      font-weight: 600;
    }
    .chip:disabled { opacity: .5; cursor: not-allowed; }

    /* ===== 操作按钮 ===== */
    .actions { display: flex; gap: 10px; }
    .btn {
      font-size: 18px; font-weight: 700; letter-spacing: 3px;
      color: #1a1205;
      background: linear-gradient(180deg, #ffd98a, var(--gold) 55%, var(--gold-dark));
      border: none; border-radius: 999px;
      padding: 15px 0;
      cursor: pointer;
      flex: 1;
      box-shadow: 0 10px 24px rgba(232, 179, 75, .28), inset 0 1px 0 rgba(255, 255, 255, .5);
      transition: transform .08s ease, box-shadow .2s ease, filter .2s ease;
    }
    .btn:active { transform: translateY(2px) scale(.99); box-shadow: 0 6px 14px rgba(232, 179, 75, .22); }
    .btn:disabled { filter: grayscale(.4); opacity: .7; cursor: not-allowed; }
    .btn.ghost {
      flex: 0 0 auto;
      padding: 15px 20px;
      background: transparent;
      color: var(--muted);
      border: 1px solid rgba(255, 255, 255, .22);
      box-shadow: none;
      letter-spacing: 2px;
    }
    .btn.ghost:active { background: rgba(255, 255, 255, .06); }

    .status { font-size: 13px; color: var(--gold); margin-top: 14px; min-height: 18px; letter-spacing: 1px; }

    /* ===== 结果卡片网格 ===== */
    .result-grid { display: grid; gap: 12px; margin-top: 18px; }
    .result-grid.cols-1 { grid-template-columns: 1fr; }
    .result-grid.cols-2 { grid-template-columns: repeat(2, 1fr); }
    .result-grid.cols-3 { grid-template-columns: repeat(3, 1fr); }

    .hero-card {
      position: relative;
      background: linear-gradient(180deg, #172b40, var(--card));
      border: 1px solid rgba(232, 179, 75, .18);
      border-radius: 16px;
      padding: 12px 10px 14px;
      text-align: center;
      opacity: .45;
      transition: opacity .25s ease, box-shadow .25s ease;
    }
    .hero-card.rolling, .hero-card.done { opacity: 1; }
    .hero-card.rolling { animation: pulse .5s ease infinite; }

    .hero-card .lane-tag {
      position: absolute; top: 8px; left: 8px;
      font-size: 11px; font-weight: 600;
      color: #1a1205;
      padding: 2px 8px; border-radius: 999px;
      background: var(--gold);
      z-index: 2;
    }

    .hero-card .img-box {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(255, 255, 255, .03);
      border-radius: 12px;
      overflow: hidden;
    }
    .cols-1 .img-box { height: 300px; }
    .cols-2 .img-box { height: 150px; }
    .cols-3 .img-box { height: 118px; }
    .hero-card .img-box img { width: 100%; height: 100%; object-fit: contain; display: block; }
    .hero-card .fb {
      width: 100%; height: 100%;
      align-items: center; justify-content: center;
      font-size: 20px; font-weight: 800; color: var(--gold);
      letter-spacing: 3px;
    }

    .hero-card .name { font-size: 17px; font-weight: 700; margin-top: 8px; line-height: 1.2; word-break: keep-all; }
    /* 名字较长（如“元流之子(辅助)”）时自动缩小，避免折行 */
    .hero-card .name.long { font-size: 13px; letter-spacing: -0.2px; }
    .cols-1 .hero-card .name.long { font-size: 22px; }
    .hero-card .title { font-size: 11px; color: var(--muted); margin-top: 4px; }
    .cols-1 .hero-card .name { font-size: 30px; }
    .cols-1 .hero-card .title { font-size: 14px; }
    .cols-1 .fb { font-size: 30px; }

    /* 动画 */
    @keyframes pulse {
      0%, 100% { box-shadow: 0 0 0 2px rgba(232, 179, 75, .25); }
      50%      { box-shadow: 0 0 0 3px rgba(232, 179, 75, .55); }
    }
    @keyframes pop {
      0%   { transform: scale(.8); opacity: .2; }
      60%  { transform: scale(1.06); opacity: 1; }
      100% { transform: scale(1); opacity: 1; }
    }
    .hero-card.settle { animation: pop .35s ease; }
  </style>
</head>
<body>
  <main class="app">
    <h1>王者荣耀 · 英雄抽签</h1>
    <p class="sub">选好分路和人数，抽出你的开黑阵容</p>

    <!-- 选择器 -->
    <section class="panel">
      <div class="group">
        <div class="group-label">选择分路</div>
        <div class="chips" id="laneChips"></div>
      </div>
      <div class="group">
        <div class="group-label">开黑人数</div>
        <div class="chips" id="sizeChips"></div>
      </div>
    </section>

    <!-- 操作按钮 -->
    <div class="actions">
      <button class="btn" id="drawBtn">开始抽签</button>
      <button class="btn ghost" id="resetBtn">重置</button>
    </div>
    <p class="status" id="status"></p>

    <!-- 抽签结果 -->
    <div class="result-grid cols-2" id="resultGrid"></div>
  </main>

  <script>
    // ===== 英雄数据（已过滤，内嵌，避免 fetch 本地文件跨域报错） =====
    // 名单里只去掉：isLimitHero 为 true、new_type 为 1 的条目（体验服/未上线英雄）。
    // 心魔六耳、元流之子各形态均已包含在内。
    // 想增删英雄，直接改这个数组即可。roles 是分路，用 | 分隔：
    //   1=对抗路  2=打野  3=中路  4=射手  5=辅助
    const heroList = __HERO_DATA__;

    // ===== 配置 =====
    const LANES = [
      { key: 'all', label: '不限分路', role: null, color: '#e8b34b' },
      { key: '1',   label: '对抗路',   role: '1',  color: '#e86a4a' },
      { key: '2',   label: '打野',     role: '2',  color: '#9b6bff' },
      { key: '3',   label: '中路',     role: '3',  color: '#4aa3e8' },
      { key: '5',   label: '辅助',     role: '5',  color: '#3fc6c0' },
      { key: '4',   label: '射手',     role: '4',  color: '#4ac98a' },
    ];
    const SIZES = [
      { n: 1, label: '单排' },
      { n: 2, label: '双排' },
      { n: 3, label: '三排' },
      { n: 4, label: '四排' },
      { n: 5, label: '五排' },
    ];
    // 逐级减速的闪烁节奏（毫秒），越到后面间隔越长，制造“快→慢”的期待感
    const ROLL_DELAYS = [55, 55, 60, 60, 65, 72, 80, 90, 102, 116, 132, 152, 176, 205, 240, 280];
    const GAP_BETWEEN = 500;   // 上一个英雄定格后、抽下一个前的停顿（毫秒）

    // ===== 页面元素 =====
    const laneChipsEl = document.getElementById('laneChips');
    const sizeChipsEl = document.getElementById('sizeChips');
    const gridEl      = document.getElementById('resultGrid');
    const drawBtn     = document.getElementById('drawBtn');
    const resetBtn    = document.getElementById('resetBtn');
    const statusEl    = document.getElementById('status');

    // ===== 状态 =====
    let currentLane = 'all';
    let currentSize = 1;
    let used = new Set();   // 本轮已经抽过的英雄 ename，避免重复；点“重置”清空
    let drawing = false;

    // 官方立绘链接（ename 换成英雄编号）
    function imgUrl(ename) {
      return 'https://game.gtimg.cn/images/yxzj/img201606/skin/hero-info/' + ename + '/' + ename + '-bigskin-1.jpg';
    }

    // 官方小头像（新英雄没有大图时的兜底）
    function imgUrlSmall(ename) {
      return 'https://game.gtimg.cn/images/yxzj/img201606/heroimg/' + ename + '/' + ename + '.jpg';
    }

    // 取英雄的分路列表
    function heroLanes(h) { return (h.roles || '').split('|').filter(Boolean); }
    function laneLabel(role) { return (LANES.find(l => l.role === role) || {}).label || ''; }

    // 根据人数决定结果网格列数：单排用大卡片，2/4 人两列，3/5 人三列
    function colsClass(n) {
      if (n === 1) return 'cols-1';
      if (n === 2 || n === 4) return 'cols-2';
      return 'cols-3';
    }

    // 渲染某张卡片（更新图片 / 名字 / 称号）
    function renderCard(card, h) {
      const nameEl = card.querySelector('.name');
      nameEl.textContent = h.cname;
      nameEl.classList.toggle('long', h.cname.length > 4);
      card.querySelector('.title').textContent = h.title;
      const img = card.querySelector('img');
      const fb  = card.querySelector('.fb');
      // 先清掉上一次的 onerror，避免上次加载失败影响本次（修复“图片不更新”）
      img.onerror = null;
      img.dataset.fallback = '';
      img.style.display = 'block';
      fb.style.display = 'none';
      img.src = imgUrl(h.ename);
      // 大图 404 时先用官方小头像顶上，小头像也没有再显示英雄名
      img.onerror = function () {
        if (img.dataset.fallback !== 'small') {
          img.dataset.fallback = 'small';
          img.src = imgUrlSmall(h.ename);
          return;
        }
        img.style.display = 'none';
        fb.textContent = h.cname;
        fb.style.display = 'flex';
      };
    }

    function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

    // 抽签前预加载最终立绘，保证定格瞬间图片立即出现
    function preload(picked) {
      picked.forEach(p => { const im = new Image(); im.src = imgUrl(p.hero.ename); });
    }

    // ===== 抽签逻辑：抽出 size 个“不重复英雄 + 不重复分路” =====
    function pickTeam(laneKey, size) {
      // 决定每个坑位对应的分路
      let slots;
      if (laneKey === 'all') {
        // 不限分路：随机取 size 个不同分路（例如五排 = 每路各一个）
        const lanes = ['1', '2', '3', '4', '5'];
        for (let i = lanes.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [lanes[i], lanes[j]] = [lanes[j], lanes[i]];
        }
        slots = lanes.slice(0, size);
      } else {
        slots = new Array(size).fill(laneKey);   // 指定分路：size 个英雄都来自该分路
      }

      const picked = [];
      const pickedEnames = new Set();
      slots.forEach(lane => {
        const candidates = heroList.filter(h => heroLanes(h).indexOf(lane) !== -1);
        let avail = candidates.filter(h => !used.has(h.ename) && !pickedEnames.has(h.ename));
        if (avail.length === 0) {
          // 该分路可用的都抽过了：开启新一轮（清空历史，但保留本轮已抽的）
          used.clear();
          avail = candidates.filter(h => !pickedEnames.has(h.ename));
        }
        const hero = avail[Math.floor(Math.random() * avail.length)];
        picked.push({ hero: hero, lane: lane });
        pickedEnames.add(hero.ename);
        used.add(hero.ename);
      });
      return picked;
    }

    // 某分路可用来“闪烁”的候选英雄池
    function candidatesFor(lane) {
      return heroList.filter(h => heroLanes(h).indexOf(lane) !== -1);
    }

    // 结果区先摆好 size 个空位（暗淡占位），再逐张发牌
    function buildSlots(picked) {
      gridEl.innerHTML = '';
      gridEl.className = 'result-grid ' + colsClass(picked.length);
      picked.forEach(p => {
        const card = document.createElement('div');
        card.className = 'hero-card';

        const tag = document.createElement('span');
        tag.className = 'lane-tag';
        tag.textContent = laneLabel(p.lane);
        tag.style.background = (LANES.find(l => l.role === p.lane) || {}).color || '#e8b34b';
        card.appendChild(tag);

        const box = document.createElement('div');
        box.className = 'img-box';
        box.innerHTML = '<img alt="英雄立绘" style="display:none"><div class="fb" style="display:none"></div>';
        card.appendChild(box);

        const name = document.createElement('div');
        name.className = 'name'; name.textContent = '?';
        card.appendChild(name);

        const title = document.createElement('div');
        title.className = 'title'; title.textContent = '';
        card.appendChild(title);

        gridEl.appendChild(card);
        card.dataset.lane = p.lane;
      });
      return Array.from(gridEl.children);
    }

    // 发一张牌：快速随机闪烁 → 逐级减速 → 定格
    async function rollCard(card, candidates, final) {
      card.classList.add('rolling');
      for (let i = 0; i < ROLL_DELAYS.length; i++) {
        const h = candidates[Math.floor(Math.random() * candidates.length)];
        renderCard(card, h);
        await sleep(ROLL_DELAYS[i]);
      }
      card.classList.remove('rolling');
      renderCard(card, final.hero);      // 定格在最终结果
      card.classList.add('done', 'settle');
    }

    // 主流程：抽签 + 逐张发牌
    async function startDraw() {
      if (drawing) return;
      drawing = true;
      setBusy(true);

      const picked = pickTeam(currentLane, currentSize);
      preload(picked);
      const slots = buildSlots(picked);

      for (let i = 0; i < picked.length; i++) {
        statusEl.textContent = '正在抽取 ' + (i + 1) + ' / ' + picked.length + ' 位英雄…';
        await rollCard(slots[i], candidatesFor(picked[i].lane), picked[i]);
        await sleep(GAP_BETWEEN);
      }

      statusEl.textContent = '抽取完成！';
      drawBtn.textContent = '再抽一次';
      setBusy(false);
      drawing = false;
    }

    // 抽签中：禁用按钮和选择器，按钮变“抽签中…”，不可点击
    function setBusy(b) {
      drawBtn.disabled = b;
      resetBtn.disabled = b;
      document.querySelectorAll('.chip').forEach(c => (c.disabled = b));
      if (b) drawBtn.textContent = '抽签中…';
    }

    // 重置：清空历史与结果
    function resetAll() {
      if (drawing) return;
      used.clear();
      gridEl.innerHTML = '';
      statusEl.textContent = '';
      drawBtn.textContent = '开始抽签';
    }

    // ===== 生成选择器 =====
    function makeChip(parent, item, isActive, onClick) {
      const c = document.createElement('button');
      c.type = 'button';
      c.className = 'chip' + (isActive ? ' active' : '');
      c.textContent = item.label;
      c.addEventListener('click', onClick);
      parent.appendChild(c);
      return c;
    }
    LANES.forEach(l => makeChip(laneChipsEl, l, l.key === currentLane, () => {
      if (drawing) return;
      currentLane = l.key;
      laneChipsEl.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
      laneChipsEl.children[LANES.indexOf(l)].classList.add('active');
    }));
    SIZES.forEach(s => makeChip(sizeChipsEl, s, s.n === currentSize, () => {
      if (drawing) return;
      currentSize = s.n;
      sizeChipsEl.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
      sizeChipsEl.children[SIZES.indexOf(s)].classList.add('active');
    }));

    drawBtn.addEventListener('click', startDraw);
    resetBtn.addEventListener('click', resetAll);
  </script>
</body>
</html>
'''

html = HTML.replace("__HERO_DATA__", data_str)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

print(f"已生成 {OUT}，共 {len(kept)} 位英雄参与抽签。")
