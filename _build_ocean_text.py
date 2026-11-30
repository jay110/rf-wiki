#!/usr/bin/env python3
"""从腾讯文档「符文海洋文本」的校对稿生成站内数据包。

口径：只收 F 列「校对稿」有值的行（34693 条）；E 列 AI 原稿不进站。
源 CSV 由 _tdoc_fetch.py 从 sheet-mcp get_cell_data 抓取，A–F 六列。
每条：[序号, 分类, 日文, 英文(参考), 中文(校对稿)]
"""
import csv
import io
import json
import os

SRC = r'G:/wit_tools/work/_ocean_doc/校对润色文本.csv'
OUT = r'G:/wit_tools/work/RF_WIKI/js/ocean_text.js'

rows = list(csv.reader(io.open(SRC, encoding='utf-8')))[1:]
out = []
for r in rows:
    if not r or not r[0].strip().isdigit():
        continue
    if len(r) < 6 or not r[5].strip():
        continue          # 未校对的行不进站
    out.append([
        int(r[0]),
        r[1].strip(),
        r[2],
        r[3] if len(r) > 3 else '',
        r[5],
    ])

out.sort(key=lambda x: x[0])
nos = [x[0] for x in out]
assert len(nos) == len(set(nos)), '序号有重复'
assert 30000 < len(out) < 40000, '条数异常：%d' % len(out)

head = '''/* 符文工房 海洋 —— 游戏文本校对稿（按需加载，只有打开「海洋文本」页才下载）
 *
 * 源：腾讯文档「符文海洋文本」→「校对润色文本」sheet 的 F 列（校对稿）。
 * 口径：只收 F 列有值的 %d 条；未校对的 10451 条一律不进站，
 *       E 列 AI 原稿也不拿来填空——宁可少，不拿没核过的稿冒充定稿。
 * 格式：[序号, 分类, 日文, 英文(参考), 中文(校对稿)]
 * 由 _build_ocean_text.py 生成，勿手改。
 */
const OCEAN_TEXT = ''' % len(out)

body = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(head + body + ';\n')

print('写出 %d 条，%d 字节，序号 %d-%d，分类 %d 个' % (
    len(out), os.path.getsize(OUT), nos[0], nos[-1], len(set(x[1] for x in out))))
