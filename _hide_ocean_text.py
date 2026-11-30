#!/usr/bin/env python3
"""隐藏「海洋奇缘文本对照」：从菜单/计数/搜索的元数据里摘掉，但保留正文与数据包。"""
import io

path = 'gen_pages_meta.js'
s = io.open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')

old = """const meta = PAGES.map(p => {
    const o = { key: p.key, group: p.group, title: p.title, icon: p.icon };
    if (p.gms) o.gms = p.gms.slice();
    return o;
});"""
new = """/* 隐藏条目：只从菜单／计数／搜索索引用的元数据里摘掉。
   PAGES 正文与专属数据包都保留 —— 直接输 #/page/ocean_text 仍能打开，
   想恢复只要从这里删掉这一行再跑 node _build_chunks.js。 */
const HIDDEN_KEYS = new Set(['ocean_text']);
const meta = PAGES.filter(p => !HIDDEN_KEYS.has(p.key)).map(p => {
    const o = { key: p.key, group: p.group, title: p.title, icon: p.icon };
    if (p.gms) o.gms = p.gms.slice();
    return o;
});"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new, 1)
io.open(path, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n'))
print('ok', path)
