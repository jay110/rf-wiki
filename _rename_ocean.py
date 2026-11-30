#!/usr/bin/env python3
"""作品名：符文工房 海洋 → 符文工房 海洋奇缘。

只改站内的作品名引用与简称；攻略本书名《符文工厂海洋》、游戏内文本
（js/ocean_text.js）和历史更新日志保持原样——前者是资料名，后者是照录。
"""
import glob
import io
import os

ROOT = 'G:/wit_tools/work/RF_WIKI/'
OLD = '符文工房 海洋'
NEW = '符文工房 海洋奇缘'

changed = []
for p in glob.glob(ROOT + 'js/*.js'):
    b = os.path.basename(p)
    if b.startswith('k-') or b in ('ocean_text.js', 'changelog.js', 'changelog-head.js'):
        continue
    s = io.open(p, encoding='utf-8', newline='').read()
    if OLD not in s:
        continue
    n = s.count(OLD)
    # 不碰已经是新名的（防止重复替换）
    s = s.replace(OLD + '奇缘', OLD + '奇缘').replace(OLD, NEW)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
    changed.append((b, n))

# GAMES 简称
p = ROOT + 'js/data.js'
s = io.open(p, encoding='utf-8', newline='').read()
old = "id: 'rfo', no: 'O', name: '" + NEW + "', short: '海洋',"
assert s.count(old) == 1, 'data.js 简称锚点没找到'
s = s.replace(old, "id: 'rfo', no: 'O', name: '" + NEW + "', short: '海洋奇缘',")
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('GAMES name/short 已改')

# 新页标题
p = ROOT + 'js/pages.js'
s = io.open(p, encoding='utf-8', newline='').read()
old = "title: '海洋文本对照'"
assert s.count(old) == 1
s = s.replace(old, "title: '海洋奇缘文本对照'")
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('页面标题已改')

for b, n in changed:
    print('  %-26s %d 处' % (b, n))
print('合计 %d 个源文件' % len(changed))
