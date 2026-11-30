# -*- coding: utf-8 -*-
"""从《符文工房 4》完全流程攻略（i7GG 樱桃小乐乐）抽出「完全流程攻略」七部，生成 js/rf4main.js。

源文件 UTF-8（454KB / 10277 行）。主线范围：第 1 行「【符文工房 4】完全流程攻略[第一部 1]」
到「【符文工房 4】游戏常见问题指南 Q&A 攻略」之前（第 1375 行）。后面的喜好、依赖、
节日等章节**不属于主线**，不进这份数据。

行前缀（已逐类核对 1330 行）：
    【符文工房 4】完全流程攻略[第X部 Y]   -> 部标题（7 个）
    · xxx          -> 步骤（406）
    ■ xxx          -> 提示项／操作项（177，含 BOSS 应对与操作键位）
    ♪ 乐乐 de 提示  -> 提示块标题（19）
    > xxx          -> BOSS 战法细分（53）
    BOSS xxx       -> BOSS 标题（28）
    ● xxx          -> 宝箱／怪物列表项（466）
    其它非空行      -> 地点标题或正文续行（138）

脚本只做「定位章节 + 去掉行首的符号前缀 + 归类」，**不改一个字**：标点、日文原名、
括号里的中文译名、表情（~、OK~）、[Lv.200] 之类的等级标注一律照录。
用法：python3 _build_rf4_main.py
"""
import io
import os
import re

SRC = r'G:/wit_tools/work/_rf4book/rf4.txt'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'js', 'rf4main.js')

text = open(SRC, 'rb').read().decode('utf-8')
if text.startswith('\ufeff'):
    text = text[1:]
lines = text.splitlines()

# ---- 主线边界：第一篇「完全流程攻略」到「游戏常见问题指南 Q&A」之前 ----
start = next(i for i, l in enumerate(lines) if l.startswith('【符文工房 4】完全流程攻略'))
end = next(i for i, l in enumerate(lines)
           if i > start and l.startswith('【符文工房 4】游戏常见问题'))
body = lines[start:end]

# ---- 按「部」切分；部首行单独记标题，正文归类 ----
PARTS = []
cur = None
for raw in body:
    s = raw.strip()
    m = re.match(r'^【符文工房 4】完全流程攻略\[(.+?)\]$', s)
    if m:
        cur = {'name': m.group(1), 'items': [], 'ops': [], 'intro': []}
        PARTS.append(cur)
        continue
    if not s or cur is None:
        continue

    # 第一部开头是「游戏简介 + 操作键位」——不是主线步骤，单独抽出来。
    # 只认第一部的开头：键位行是「键名 + 空格 + 作用」，其它部的 loc 都是地点名。
    if cur['name'].startswith('第一部') and not any(k == 'step' for k, _ in cur['items']):
        if s.startswith('■') and s[1:].strip() == '操作':
            continue                      # 「操作」这个 ■ 标题本身不进正文
        mop = re.match(r'^(滑杆/十字键|START 键/select 键|[ABXYLR] 键)\s+(.+)$', s)
        if mop:
            cur['ops'].append([mop.group(1), mop.group(2)])
            continue
        if re.match(r'^(《符文工房 4》是一款|幻想世界里)', s):
            cur['intro'].append(s)        # 开头那两句游戏简介
            continue

    if s.startswith('♪'):
        cur['items'].append(['tip-h', s[1:].strip()])
    elif s.startswith('■'):
        cur['items'].append(['tip', s[1:].strip()])
    elif s.startswith('·'):
        cur['items'].append(['step', s[1:].strip()])
    elif s.startswith('>'):
        cur['items'].append(['fight', s[1:].strip()])
    elif s.startswith('BOSS'):
        cur['items'].append(['boss', s.strip()])
    elif s.startswith('●'):
        cur['items'].append(['li', s[1:].strip()])
    elif ('固定宝箱入手道具' in s) or ('出现宝箱' in s) or ('出现怪物' in s):
        cur['items'].append(['list-h', s])
    else:
        cur['items'].append(['loc', s])

# ---- 统计（全部从归类后的表算，不硬编码）----
def count(kind):
    return sum(1 for p in PARTS for it in p['items'] if it[0] == kind)

N_STEP = count('step')
N_BOSS = count('boss')
N_FIGHT = count('fight')
N_TIP = count('tip-h')
N_BOXH = sum(1 for p in PARTS for it in p['items'] if it[0] == 'list-h' and '宝箱' in it[1])
N_MONH = sum(1 for p in PARTS for it in p['items'] if it[0] == 'list-h' and '怪物' in it[1])
N_LI = count('li')


def js(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'").replace('\r', '') + "'"


out = []
out.append('/* 符文工房 4 完全流程攻略 —— 单一来源：《符文工房 4》完全流程攻略')
out.append('   （i7GG 极击游戏网 / 樱桃小乐乐，www.i7GG.com）「完全流程攻略」七部')
out.append('   由 _build_rf4_main.py 从 UTF-8 原文切分生成，勿手改。')
out.append('   只做「定位章节 + 去行首符号 + 归类」，一个字都没改：日文原名、中文译名、')
out.append('   标点、等级标注（如 [Lv.200]）、语气词（~、OK~）一律照录。 */')
out.append('var RF4_MAIN = {')
out.append("    src: '《符文工房 4》完全流程攻略（i7GG 樱桃小乐乐）',")
out.append("    parts: [")
for p in PARTS:
    out.append('        { name: %s, ops: [' % js(p['name']))
    for k, v in p['ops']:
        out.append('            [%s, %s],' % (js(k), js(v)))
    out.append('        ], intro: [')
    for v in p['intro']:
        out.append('            %s,' % js(v))
    out.append('        ], items: [')
    for kind, s in p['items']:
        out.append('            [%s, %s],' % (js(kind), js(s)))
    out.append('        ] },')
out.append('    ]')
out.append('};')
out.append('')

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(out))

print('部 %d，步骤 %d，BOSS %d，战法细分 %d，提示块 %d，宝箱表 %d，怪物表 %d，列表项 %d'
      % (len(PARTS), N_STEP, N_BOSS, N_FIGHT, N_TIP, N_BOXH, N_MONH, N_LI))
for p in PARTS:
    print('  %-10s %3d 行' % (p['name'], len(p['items'])))
