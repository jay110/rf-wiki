#!/usr/bin/env python3
"""把镜像线路从 fastly + testingcf 双节点切到 cdn.jsdmirror.com 单节点。"""
import io

def edit(path, pairs):
    s = io.open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, '%s: 期望匹配 1 处，实际 %d 处：%r' % (path, n, old[:70])
        s = s.replace(old, new, 1)
    io.open(path, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n'))
    print('ok', path)

edit('index.html', [
("""            /* 两个节点分工，实测（167KB 内核包 / 70KB 图）：
                 fastly      JS、CSS 0.5 秒 —— 但对 png/jpg/webp 一律 301 到 raw.githubusercontent.com，
                             国内基本连不上，图会全空；
                 testingcf   位图直接 200，70KB 约 2 秒；JS 慢些（2 秒），所以只让它发图。
               gcore 与 testingcf 同家备用，哪天都不通就把 IMG_HOST 换过去试。 */
            var HOST = 'fastly';
            var IMG_HOST = 'testingcf';
            var VER = '@' + (REF || 'latest') + '/';
            var CDN = 'https://' + HOST + '.jsdelivr.net/gh/jay110/rf-wiki' + VER;
            var IMG = 'https://' + IMG_HOST + '.jsdelivr.net/gh/jay110/rf-wiki' + VER;""",
"""            /* 单一国内节点：jsdmirror 完全兼容 jsDelivr 路径，免费、免注册。
               实测本仓库 7cf2a13：内核包 0.13 秒、图片 2 秒且没有 301、
               6.4MB 文本包 1.3 秒（4.9MB/s），三类资源都直接 200，
               sha256 与本地逐字节一致。原先的双节点分工因此可以删掉：
               fastly 对 png 一律 301 到 raw.githubusercontent.com，国内基本连不上。
               注意：免费镜像没有 SLA，线路挂了就用 ?src=gh 回直连兜底。 */
            var MIRROR = 'https://cdn.jsdmirror.com/gh/jay110/rf-wiki';
            var VER = '@' + (REF || 'latest') + '/';
            var CDN = MIRROR + VER;
            var IMG = CDN;   /* 同一个节点发图：png 不 301、不跳 raw */"""),

("""            /* 站点图标是 HTML 里的静态 link，走的是 base（fastly），png 会被 301 掉；
               解析完再指到图片节点上，标签页与「添加到主屏」的图标才不会缺。 */
            if (pick === 'cdn') {
                document.addEventListener('DOMContentLoaded', function () {
                    var ls = document.querySelectorAll('link[rel="icon"],link[rel="apple-touch-icon"]');
                    for (var i = 0; i < ls.length; i++) {
                        var h = ls[i].getAttribute('href') || '';
                        if (h.indexOf('assets/') === 0) ls[i].href = IMG + h;
                    }
                });
            }
""", ""),

("""           镜像线路下 <base> 指向 fastly.jsdelivr.net，文档本身却还在 jay110.github.io。
           href="#/setting" 这种只换 hash 的链接，浏览器会按 base 去解析，得到的是
           fastly…/@sha/#/setting —— 域都换了，就不再算「同文档锚点」，浏览器会真的发一次
           导航请求；jsDelivr 对目录返回的是文件列表页，整站就这么跳走了。""",
"""           镜像线路下 <base> 指向 cdn.jsdmirror.com，文档本身却还在 jay110.github.io。
           href="#/setting" 这种只换 hash 的链接，浏览器会按 base 去解析，得到的是
           cdn.jsdmirror.com…/@sha/#/setting —— 域都换了，就不再算「同文档锚点」，浏览器会真的发一次
           导航请求；镜像对目录返回的是文件列表页，整站就这么跳走了。"""),

("""        /* 镜像线路不注册 SW：脚本来自 cdn.jsdelivr.net，跨域资源进不了本站的预缓存名单，""",
"""        /* 镜像线路不注册 SW：脚本来自 cdn.jsdmirror.com，跨域资源进不了本站的预缓存名单，"""),
])

edit('js/app.js', [
("""/* ── 图片走另一条镜像 ──────────────────────────────────────────
   jsDelivr 的 fastly 节点最快（167KB 的内核包 0.5 秒），但它对 png/jpg/webp
   一律 301 到 raw.githubusercontent.com —— 国内基本连不上，图全变空。
   testingcf 节点对图片直接 200（实测 70KB 约 2 秒），所以位图单独用它。
   前缀由 index.html 的线路脚本给出（window.__IMG_BASE），这里只兜一个默认值，
   免得以后改版本号要改两处。 */
const IMG_CDN = 'https://testingcf.jsdelivr.net/gh/jay110/rf-wiki@main/';""",
"""/* ── 图片前缀 ──────────────────────────────────────────────────
   现在 JS 与图片走同一个镜像节点 cdn.jsdmirror.com：png 直接 200，
   不再 301 到 raw.githubusercontent.com，双节点分工那套已删。
   前缀由 index.html 的线路脚本给出（window.__IMG_BASE），这里只兜一个默认值，
   免得以后改版本号要改两处。 */
const IMG_CDN = 'https://cdn.jsdmirror.com/gh/jay110/rf-wiki@main/';"""),
])

edit('sw.js', [("const CACHE = 'rfwiki-swr-v7';", "const CACHE = 'rfwiki-swr-v8';")])
