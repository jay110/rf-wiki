#!/usr/bin/env python3
"""加「检测到新版 → 弹刷新提示条」。"""
import io

def edit(path, pairs):
    s = io.open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, '%s: 期望 1 处，实际 %d：%r' % (path, n, old[:60])
        s = s.replace(old, new, 1)
    io.open(path, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n'))
    print('ok', path)

edit('index.html', [
("            var REF = '3c65d4f';",
 "            var REF = '3c65d4f';\n            window.__BUILD_REF = REF;   /* 给新版检测脚本比对用 */"),

("""        }, 8000);
    </script>
</body>""",
"""        }, 8000);
    </script>

    <!-- 新版提示：SW 是 stale-while-revalidate，内容更新后当前标签页仍拿旧缓存，
         不点刷新就一直看到旧版。这里拿线上 index.html 的 REF 跟当前版本比对，
         不同就弹条；点刷新先清 SW 缓存再重载，否则导航请求还是会命中缓存壳。 -->
    <script>
        (function () {
            var REF = window.__BUILD_REF || '';
            if (!REF) return;
            var KEY = 'rfwiki.newver.hidden';
            var busy = false, shown = false;

            function drop() {
                var el = document.getElementById('newverTip');
                if (el && el.parentNode) el.parentNode.removeChild(el);
            }

            function show() {
                if (document.getElementById('newverTip')) return;
                var d = document.createElement('div');
                d.id = 'newverTip';
                d.className = 'newver-tip';
                d.innerHTML = '<span>内容有更新，刷新即可看到新版</span>'
                    + '<button type="button" class="nv-go">刷新</button>'
                    + '<button type="button" class="nv-no" aria-label="关闭提示">×</button>';
                document.body.appendChild(d);
                d.querySelector('.nv-go').addEventListener('click', function () {
                    if (busy) return;
                    busy = true;
                    (async function () {
                        try {
                            if ('serviceWorker' in navigator) {
                                var regs = await navigator.serviceWorker.getRegistrations();
                                for (var i = 0; i < regs.length; i++) {
                                    var w = regs[i].waiting || regs[i].active;
                                    if (w) w.postMessage({ type: 'SKIP_WAITING' });
                                }
                                var keys = await caches.keys();
                                await Promise.all(keys.map(function (k) { return caches.delete(k); }));
                            }
                        } catch (e) { }
                        location.reload();
                    })();
                }, false);
                d.querySelector('.nv-no').addEventListener('click', function () {
                    try { sessionStorage.setItem(KEY, '1'); } catch (e) { }
                    drop();
                }, false);
            }

            function check() {
                if (busy || shown) return;
                busy = true;
                (async function () {
                    try {
                        /* 时间戳绕开 Pages CDN 与 SWR：拿到的是线上真实的 HTML。 */
                        var u = new URL('index.html', location.href);
                        u.searchParams.set('t', String(Date.now()));
                        var r = await fetch(u.href, { cache: 'no-store' });
                        if (r.ok) {
                            var m = /var REF = '([^']*)'/.exec(await r.text());
                            if (m && m[1] && m[1] !== REF) {
                                shown = true;
                                show();
                                return;
                            }
                        }
                    } catch (e) { }
                    finally { busy = false; }
                })();
            }

            try { if (sessionStorage.getItem(KEY) === '1') return; } catch (e) { }
            /* 首屏后 3.5 秒才查一次，不抢首屏带宽；之后 2 分钟一次 + 切回标签页时查。 */
            setTimeout(check, 3500);
            setInterval(check, 120000);
            document.addEventListener('visibilitychange', function () {
                if (!document.hidden) check();
            }, false);
        })();
    </script>
</body>"""),
])

edit('css/main.css', [("/* ============ 分区标题 ============ */\n.section-title {",
"""/* ============ 新版提示条 ============ */
/* 落在 tabbar 上方，不挡四个 tab；z-index 低于 tabbar(998) 与标题屏(9999) */
.newver-tip {
    position: fixed;
    z-index: 997;
    left: 50%;
    bottom: 4.3rem;
    transform: translateX(-50%);
    width: calc(100% - 1.2rem);
    max-width: 27rem;
    display: flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.5rem 0.55rem 0.5rem 0.85rem;
    border-radius: 0.5rem;
    background: #21312a;
    color: #eef4ef;
    font-size: 0.74rem;
    box-shadow: 0 6px 22px rgba(0, 0, 0, 0.25);
    animation: nvup 0.25s ease-out;
}

@keyframes nvup {
    from { opacity: 0; transform: translate(-50%, 8px); }
    to { opacity: 1; transform: translate(-50%, 0); }
}

.newver-tip span {
    flex: 1;
    min-width: 0;
}

.newver-tip button {
    flex: none;
    border: 0;
    border-radius: 0.32rem;
    font-family: inherit;
    cursor: pointer;
    -webkit-tap-highlight-color: transparent;
}

.newver-tip .nv-go {
    padding: 0.34rem 0.72rem;
    background: var(--green-bright);
    color: #fff;
    font-size: 0.72rem;
    font-weight: 600;
}

.newver-tip .nv-no {
    padding: 0.2rem 0.3rem;
    background: transparent;
    color: #9db0a2;
    font-size: 1rem;
    line-height: 1;
}

/* ============ 分区标题 ============ */
.section-title {""")])

edit('sw.js', [
("const CACHE = 'rfwiki-swr-v8';", "const CACHE = 'rfwiki-swr-v9';"),
("""self.addEventListener('fetch', function (e) {""",
"""/* 新版提示条点「刷新」时发来：先放新 SW 上来，再让页面清缓存重载。 */
self.addEventListener('message', function (e) {
    if (e.data && e.data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', function (e) {"""),
])
