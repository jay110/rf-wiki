#!/usr/bin/env python3
"""把「海洋文本」页接进 wiki：PAGES 条目、渲染函数、交互绑定、清单与分包。"""
import io

ROOT = 'G:/wit_tools/work/RF_WIKI/'


def rw(p, fn):
    s = io.open(ROOT + p, encoding='utf-8', newline='').read()
    s2 = fn(s)
    assert s2 != s, p + ' 没有改动'
    io.open(ROOT + p, 'w', encoding='utf-8', newline='').write(s2)
    print('改', p)


# ---------- 1. PAGES 条目 ----------
def pages(s):
    anchor = "    {\r\n        key: 'changelog', group: 'lore', title: '更新日志', icon: 'note',"
    assert s.count(anchor) == 1, s.count(anchor)
    entry = (
        "    {\r\n"
        "        key: 'ocean_text', group: 'lore', title: '海洋文本对照', icon: 'book',\r\n"
        "        gms: ['rfo'],\r\n"
        "        body: () => (typeof OCEAN_TEXT === 'undefined'\r\n"
        "            ? '<p class=\"p\">海洋文本正在载入……稍等一下会自动出现。</p>'\r\n"
        "            : oceanTextHtml())\r\n"
        "    },\r\n"
    )
    s = s.replace(anchor, entry + anchor)
    # 渲染函数追加到文件末尾
    fn = r'''

/* ------------------------------------------------------------
   海洋文本对照（《符文工房 海洋》）
   数据来自腾讯文档「符文海洋文本」的 F 列校对稿，只收已校对的条目。
   首屏只画 40 行——34693 行一次性 innerHTML 会把手机卡住。
   ------------------------------------------------------------ */
function oceanTextHtml() {
    const D = (typeof OCEAN_TEXT !== 'undefined') ? OCEAN_TEXT : null;
    if (!D || !D.length) return '<p class="p gray">海洋文本数据没能载入。</p>';
    const cats = {};
    D.forEach(r => { cats[r[1]] = (cats[r[1]] || 0) + 1; });
    const keys = Object.keys(cats).sort((a, b) => cats[b] - cats[a] || a.localeCompare(b));
    const opts = keys.map(k =>
        `<option value="${escHtml(k)}">${escHtml(k)}（${cats[k]}）</option>`).join('');
    return `
    <div class="content">
        <div class="head">
            <div class="h1">海洋文本对照</div>
            <div class="time">资料与设定　·　${D.length.toLocaleString()} 条已校对</div>
        </div>
        <p class="p">《符文工房 海洋》的游戏文本，按腾讯文档「符文海洋文本」的<b>校对稿（F 列）</b>收录。<b>只收已校对的 ${D.length.toLocaleString()} 条</b>；表里还没校对的 10451 条不进站，AI 原稿也不拿来填空。序号沿用原表 A 列，方便回表对照。</p>
        <div class="otbar">
            <input id="otQ" type="search" autocomplete="off" placeholder="搜中文 / 日文 / 英文 / 序号 / 分类">
            <select id="otCat" aria-label="按分类筛选"><option value="">全部分类（${keys.length}）</option>${opts}</select>
            <span id="otCount" class="otcount"></span>
        </div>
        <div class="note">「英文（参考）」是原表 D 列，只作对照，不参与译名裁决；窄屏下这列自动隐藏。换行按原稿保留，<code>{}</code> 变量与 <code>&lt;_XXX_&gt;</code> 标签原样照录。</div>
        <table class="mon-table ot-table">
            <thead><tr><th>序号</th><th>分类</th><th>日文原文</th><th>中文校对稿</th><th>英文参考</th></tr></thead>
            <tbody id="otBody"></tbody>
        </table>
        <div id="otPager" class="otpager"></div>
        <div class="hr"></div>
        <p class="p gray" style="font-size:0.74rem">文本为玩家校对成果，非官方译文；只供查阅对照，不替代游戏内文本。发现错处请以原表 F 列为准。</p>
    </div>`;
}
'''
    s += fn.replace('\n', '\r\n')
    return s


rw('js/pages.js', pages)


# ---------- 2. app.js 交互 ----------
def app(s):
    anchor = "    /* 首页搜索 + 边打字边出条目建议 */"
    assert s.count(anchor) == 1, s.count(anchor)
    s = s.replace(anchor,
                  "    /* 海洋文本：筛选、搜索、分页都在已下好的数据包里做，不再发请求 */\r\n"
                  "    if (document.getElementById('otBody')) bindOceanText();\r\n"
                  "\r\n" + anchor)

    fn = r'''

/* 海洋文本页的本地筛选：34693 条都在内存里，一次 filter 约十几毫秒。
   表格只画当前页 40 行，避免在一个 <tbody> 里塞几万个节点。 */
function bindOceanText() {
    const D = (typeof OCEAN_TEXT !== 'undefined') ? OCEAN_TEXT : [];
    const q = document.getElementById('otQ');
    const sel = document.getElementById('otCat');
    const body = document.getElementById('otBody');
    const cnt = document.getElementById('otCount');
    const pager = document.getElementById('otPager');
    if (!body || !q || !sel) return;
    const SIZE = 40;
    let view = D, page = 0;

    const cell = t => escHtml(t || '').replace(/\r?\n/g, '<br>');
    const rows = list => list.map(r => {
        const hay = (r[0] + ' ' + r[1] + ' ' + r[2] + ' ' + r[3] + ' ' + r[4]).toLowerCase();
        return `<tr data-s="${escHtml(hay)}"><td class="nw ot-no">${r[0]}</td>`
            + `<td class="ot-cat">${cell(r[1])}</td>`
            + `<td class="ot-jp" lang="ja">${cell(r[2])}</td>`
            + `<td class="ot-cn">${cell(r[4])}</td>`
            + `<td class="ot-en">${cell(r[3])}</td></tr>`;
    }).join('');

    const paint = () => {
        const from = page * SIZE;
        body.innerHTML = rows(view.slice(from, from + SIZE));
        if (cnt) cnt.textContent = view.length
            ? (view.length.toLocaleString() + ' 条 · 第 ' + (page + 1)
                + '/' + Math.ceil(view.length / SIZE) + ' 页')
            : '没有命中';
        if (!pager) return;
        const np = Math.ceil(view.length / SIZE);
        if (np <= 1) { pager.innerHTML = ''; return; }
        const btn = (n, label, dis) =>
            `<button type="button" class="otpg${n === page ? ' on' : ''}"`
            + ` data-p="${n}"${dis ? ' disabled' : ''}>${label}</button>`;
        const list = [];
        list.push(btn(Math.max(0, page - 1), '‹', page === 0));
        let a = Math.max(0, Math.min(page - 2, np - 5));
        let b = Math.min(np, a + 5);
        if (page < 3) b = Math.min(np, 5);
        if (page > np - 4) { a = Math.max(0, np - 5); b = np; }
        for (let i = a; i < b; i++) list.push(btn(i, String(i + 1), false));
        list.push(btn(Math.min(np - 1, page + 1), '›', page === np - 1));
        pager.innerHTML = list.join('');
    };

    const apply = () => {
        const v = q.value.trim().toLowerCase();
        const c = sel.value;
        view = D.filter(r => (!c || r[1] === c)
            && (!v || (r[0] + ' ' + r[1] + ' ' + r[2] + ' ' + r[3] + ' ' + r[4])
                .toLowerCase().indexOf(v) >= 0));
        page = 0;
        paint();
    };
    q.addEventListener('input', apply);
    sel.addEventListener('change', apply);
    if (pager) pager.addEventListener('click', e => {
        const b = e.target && e.target.closest ? e.target.closest('[data-p]') : null;
        if (!b) return;
        page = Number(b.dataset.p) || 0;
        paint();
        if (body.scrollIntoView) body.scrollIntoView({ block: 'start' });
    });
    paint();
}
'''
    s += fn.replace('\n', '\r\n')
    return s


rw('js/app.js', app)


# ---------- 3. 清单与分包 ----------
import json
p = 'js/_manifest.json'
d = json.load(io.open(ROOT + p, encoding='utf-8'))
if 'js/ocean_text.js' not in d['files']:
    d['files'].insert(d['files'].index('js/changelog.js'), 'js/ocean_text.js')
io.open(ROOT + p, 'w', encoding='utf-8', newline='\n').write(
    json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print('改', p)

p = '_build_chunks.js'
s = io.open(ROOT + p, encoding='utf-8').read()
old = "const PAGE_CHUNKS = { changelog: ['js/changelog.js'] };"
new = "const PAGE_CHUNKS = { changelog: ['js/changelog.js'], ocean_text: ['js/ocean_text.js'] };"
assert s.count(old) == 1
io.open(ROOT + p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new))
print('改', p)
