# -*- coding: utf-8 -*-
"""把 rf4main 页定义与渲染函数插入 js/pages.js（幂等：已有则跳过）。"""
import io, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'js', 'pages.js')
s = io.open(P, encoding='utf-8', newline='').read()
CRLF = '\r\n' in s

def norm(x):
    return x.replace('\r\n', '\n')

src = norm(s)
if 'function rf4MainHtml()' in src:
    print('已存在，跳过')
    raise SystemExit(0)

# ---- 1) 页定义：插在 rf3main 页之后 ----
anchor = """    {
        key: 'rf3main', group: 'basic', title: '主线流程', icon: 'scroll',
        gms: ['rf3'],
        body: () => rf3MainHtml()
    },
"""
assert anchor in src, 'rf3main 页锚点未找到'
page_def = """    {
        key: 'rf4main', group: 'basic', title: '主线流程', icon: 'scroll',
        gms: ['rf4'],
        body: () => rf4MainHtml()
    },
"""
src = src.replace(anchor, anchor + page_def, 1)

# ---- 2) 渲染函数：插在 rf3MainHtml 之后（requestRffHtml 注释之前）----
anchor2 = """/* 边境（RFF）的「委托」：不像别作有依赖板，走的是邮件 + 角色事件链。"""
assert anchor2 in src, 'requestRffHtml 注释锚点未找到'
FUNC = r"""/* ---------- 符文工房 4（RF4 / 含豪华版）主线流程 ----------
   单一来源：《符文工房 4》完全流程攻略（i7GG 极击游戏网 / 樱桃小乐乐）「完全流程攻略」七部。
   数据 RF4_MAIN 由 _build_rf4_main.py 从 UTF-8 原文切分生成；本页只做「按地点分段 + 由原文算统计」，
   步骤／提示／BOSS／战法／宝箱／怪物一律照录，标点、日文原名、等级标注一个字不改。 */
function rf4MainHtml() {
    const M = (typeof RF4_MAIN !== 'undefined') ? RF4_MAIN : null;
    if (!M || !M.parts.length) return '<p class="p">主线数据未加载。</p>';
    const esc = t => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    const P = M.parts;
    const cnt = k => P.reduce((a, p) => a + p.items.filter(x => x[0] === k).length, 0);
    const N_STEP = cnt('step'), N_BOSS = cnt('boss'), N_FIGHT = cnt('fight');
    const N_TIP = cnt('tip-h'), N_LI = cnt('li');
    const BOXL = P.reduce((a, p) => a + p.items.filter(x => x[0] === 'list-h' && /宝箱/.test(x[1])).length, 0);
    const MONL = P.reduce((a, p) => a + p.items.filter(x => x[0] === 'list-h' && /怪物/.test(x[1])).length, 0);

    /* 全部 BOSS 名字（含等级标注）从原文抽出，按出现顺序 */
    const bosses = [];
    P.forEach(p => p.items.forEach(x => {
        if (x[0] !== 'boss') return;
        const lv = (x[1].match(/\[(?:Lv|LV)\.(\d+)\]/) || [])[1] || '';
        const name = x[1].replace(/^BOSS\s*/, '').replace(/\[(?:Lv|LV)\.\d+\]/g, '').trim();
        bosses.push({ part: p.name, name, lv });
    }));
    const lvBoss = bosses.filter(b => b.lv);

    /* 按「地点」分段：loc 起一个新地点，其余项归到当前地点；总叙（开头两段）单独放 */
    function segments(items) {
        const segs = [];
        let cur = null;
        items.forEach(([k, v]) => {
            if (k === 'loc') {
                cur = { loc: v, rows: [], tips: [], fights: [], lists: [] };
                segs.push(cur);
            } else if (k === 'step') {
                if (!cur) { cur = { loc: '', rows: [], tips: [], fights: [], lists: [] }; segs.push(cur); }
                cur.rows.push(v);
            } else if (k === 'tip-h') {
                if (!cur) { cur = { loc: '', rows: [], tips: [], fights: [], lists: [] }; segs.push(cur); }
                cur.tips.push({ h: v, body: [] });
            } else if (k === 'tip') {
                if (!cur) { cur = { loc: '', rows: [], tips: [], fights: [], lists: [] }; segs.push(cur); }
                if (cur.tips.length) cur.tips[cur.tips.length - 1].body.push(v);
                else cur.tips.push({ h: '', body: [v] });
            } else if (k === 'boss') {
                if (!cur) { cur = { loc: '', rows: [], tips: [], fights: [], lists: [] }; segs.push(cur); }
                cur.fights.push({ boss: v, detail: [] });
            } else if (k === 'fight') {
                if (cur && cur.fights.length) cur.fights[cur.fights.length - 1].detail.push(v);
                else if (cur) cur.rows.push('> ' + v);
            } else if (k === 'list-h') {
                if (!cur) { cur = { loc: '', rows: [], tips: [], fights: [], lists: [] }; segs.push(cur); }
                cur.lists.push({ h: v, li: [] });
            } else if (k === 'li') {
                if (cur && cur.lists.length) cur.lists[cur.lists.length - 1].li.push(v);
            }
        });
        return segs;
    }

    const partHtml = P.map((p, pi) => {
        const segs = segments(p.items);
        const nStep = p.items.filter(x => x[0] === 'step').length;
        const nBoss = p.items.filter(x => x[0] === 'boss').length;
        return `
        <h3 class="h3">${esc(p.name)}　<span class="mon-desc">${nStep} 步${nBoss ? ' / ' + nBoss + ' 处 BOSS' : ''}</span></h3>
        ${(p.intro || []).length || (p.ops || []).length ? `<div class="rf4seg">
            ${(p.intro || []).map(v => `<p class="p">${esc(v)}</p>`).join('')}
            ${(p.ops || []).length ? `<h4 class="h4">基本操作（原文照录）</h4>
            ${tbl(['按键', '作用'], p.ops.map(([k, v]) => ['<code>' + esc(k) + '</code>', esc(v)]),
                { left: [1], cls: 'txt', colw: ['11rem', ''] })}` : ''}
        </div>` : ''}
        ${segs.map(sg => {
            if (!sg.loc && !sg.rows.length && !sg.tips.length && !sg.fights.length && !sg.lists.length) return '';
            return `<div class="rf4seg">
            ${sg.loc ? `<h4 class="h4">${esc(sg.loc)}</h4>` : ''}
            ${sg.rows.length ? tbl(['#', '原文'], sg.rows.map((v, i) => [String(i + 1), esc(v)]),
                { left: [1], cls: 'rfomain', colw: ['2.6rem', ''] }) : ''}
            ${sg.tips.map(t => `<div class="rf4tip">${t.h ? `<b>♪ ${esc(t.h)}</b>` : ''}
                ${t.body.map(v => `<div class="li">■ ${esc(v)}</div>`).join('')}</div>`).join('')}
            ${sg.fights.map(f => `<div class="rf4boss"><b>${esc(f.boss)}</b>
                ${f.detail.length ? `<ul class="ul">${f.detail.map(v => `<li class="li">${esc(v)}</li>`).join('')}</ul>` : ''}</div>`).join('')}
            ${sg.lists.map(l => `<div class="rf4list"><b>${esc(l.h)}</b>
                ${tbl(['#', '条目'], l.li.map((v, i) => [String(i + 1), esc(v)]),
                    { left: [1], cls: 'rfomain', colw: ['2.6rem', ''] })}</div>`).join('')}
            </div>`;
        }).join('')}`;
    }).join('');

    return `
            <p class="p">RF4 的主线攻略按<b>三部、${P.length} 篇</b>写成，一共 <b>${N_STEP} 步</b>、<b>${N_BOSS} 处 BOSS</b>。
            每一步都标了「去哪、做什么、拿到什么」，BOSS 战还逐条写了招式与走位；每座迷宫另附<b>固定宝箱</b>与<b>出现怪物</b>清单。
            下面按原顺序照录，段落与地点小标题也是原表的。</p>
            ${stat([['篇', P.length + ' 篇'], ['步骤', N_STEP + ' 步'], ['BOSS', N_BOSS + ' 处'],
                ['招式细分', N_FIGHT + ' 条'], ['提示', N_TIP + ' 处'], ['宝箱／怪物表', BOXL + ' / ' + MONL + ' 张']])}
            <div class="note"><b>这一页的文字是攻略原文，照录。</b>来源《符文工房 4》完全流程攻略
            （i7GG 极击游戏网 / 樱桃小乐乐，www.i7GG.com）。原文里的地点名用日文写法加中文括注（如「セルフィア平原（赛尔菲亚平原）」），
            步骤里的语气词（~、OK~）、等级标注（如 <code>[Lv.200]</code>）、「乐乐 de 提示」的标题都保留，去掉的只是行首的「·／■／♪／●／>」符号。</div>

            <h2 class="h2">BOSS 速查：${bosses.length} 处，其中 ${lvBoss.length} 处带等级</h2>
            <p class="p">原表在 BOSS 前直接标 <code>[Lv.xxx]</code>，从第二篇起陆续出现，到了后期几乎每场都给等级。
            <b>前期那几场不给等级</b>——表上写「—」是真的没有，不是漏填。这里的名字保留原文写法（含日文与数字后缀 2）。</p>
            ${tbl(['篇', 'BOSS（原文）', '等级'], bosses.map(b => [
                esc(b.part), '<b>' + esc(b.name) + '</b>', b.lv ? '<b>Lv.' + b.lv + '</b>' : '<span class="mon-no">—</span>']),
            { leftFirst: true, left: [1], cls: 'rfomain', colw: ['7rem', 'auto', '5rem'] })}

            <h2 class="h2">按地点照录的流程</h2>
            <p class="p">每篇一张长表，按原文顺序切成若干地点段。<b>行号是该地点内的第几步</b>（原表没有全局编号，本站不替它编）。
            「乐乐 de 提示」单独成块；BOSS 的招式与应对挂在名字下面；宝箱与怪物清单照原表分行列出。</p>
            ${partHtml}

            <h2 class="h2">照录不改的几处</h2>
            <ul class="ul">
                <li class="li"><b>地点名多数保留日文写法加中文括注</b>（「ヨクミール森」「デリリウム溶岩窟」），没有替换成站内译名——改了就没法按攻略原文回查。</li>
                <li class="li"><b>「乐乐 de 提示」照录</b>，包括那句「更新 ing...」——这是原整理者留下的话，不是本站漏写完。</li>
                <li class="li"><b>BOSS 的数字后缀照留</b>：「死亡树 2」「奇美拉 2」「グリモア 2」是原表用来区分二周目强化版的写法，不是两场一样的战斗。</li>
                <li class="li"><b>[Lv.xxx] 大小写不统一</b>：原文既有 <code>[Lv.300]</code> 也有 <code>[LV.300]</code>，本页照原样写，不统一。</li>
                <li class="li"><b>原表不给数值</b>：BOSS 除等级外没有 HP／攻防／弱点，宝箱只给道具不给概率，怪物只列名不给出现率——这些<b>不补</b>，补了就是本站自己写的东西。</li>
            </ul>
            <div class="note">数据文件：<code>js/rf4main.js</code>（<code>RF4_MAIN</code>），由 <code>_build_rf4_main.py</code>
            从 UTF-8 原文切分生成，脚本只做「定位章节 + 去行首符号 + 归类」。RF4 与豪华版共用这一份——
            <b>本站没有两版的主线差异资料</b>，既不声称「两版一样」，也不给任何一步标「豪华版新增」。</div>
            <div class="jump">
                <a href="#/page/boss">
                    <div class="jp-t">BOSS 战</div>
                    <div class="jp-s">主线 BOSS 的等级、HP、弱点与抗性</div>
                </a>
                <a href="#/page/request">
                    <div class="jp-t">委托任务</div>
                    <div class="jp-s"> RF4 的依赖板与订单系统</div>
                </a>
            </div>`;
}

"""
src = src.replace(anchor2, FUNC + anchor2, 1)

out = src.replace('\n', '\r\n') if CRLF else src
with io.open(P, 'w', encoding='utf-8', newline='') as f:
    f.write(out)
print('已插入 rf4main 页定义与渲染函数；CRLF=%s' % CRLF)
