"""三语 Sitemap 生成（V0.16.0）。

每个逻辑页面输出三条 <url>（中文 / 英文 / 阿语），每条自带三条
``<xhtml:link rel="alternate" hreflang="…">`` 指向另外两种语言，
并附 ``x-default`` 指向中文版 —— 这是 Google 官方推荐的多语言站点写法，
用来告诉搜索引擎「这三个地址是同一页面的三种语言，不要当成重复内容」。

之所以不用 django.contrib.sitemaps 的 i18n 模式：它依赖 items() 返回
(item, language) 元组，而本项目的页面是纯 static + 产品，自己拼 XML 更直观，
也能精确控制 hreflang 与 lastmod。
"""
from xml.sax.saxutils import escape

from django.conf import settings
from django.urls import reverse
from django.utils import translation

from products.models import Product

#: sitemap 中的 hreflang 代码（zh 用 zh-Hans，与 <html lang> 体系一致）
HREFLANG = {
    'zh-hans': 'zh-Hans',
    'en': 'en',
    'ar': 'ar',
}
LANGS = ('zh-hans', 'en', 'ar')

#: 静态页：url name → (changefreq, priority)
STATIC_PAGES = [
    ('home', 'weekly', '1.0'),
    ('product_list', 'weekly', '0.9'),
    ('factory', 'monthly', '0.8'),
    ('custom', 'monthly', '0.8'),
    ('contact', 'monthly', '0.8'),
]


def _localized_paths(name, args=None):
    """同一逻辑页面在三种语言下的 path（不带域名）。"""
    paths = {}
    for code in LANGS:
        with translation.override(code):
            paths[code] = reverse(name, args=args)
    return paths


def _alternates(origin, paths):
    lines = []
    for code in LANGS:
        lines.append(
            '    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>'
            % (HREFLANG[code], origin, escape(paths[code]))
        )
    # x-default：未匹配任何语言时的兜底（默认中文）
    lines.append(
        '    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>'
        % (origin, escape(paths['zh-hans']))
    )
    return '\n'.join(lines)


def build_sitemap_xml(request):
    # 用 SITE_BASE_URL 而不是 request host：健康检查/内网访问不会污染 sitemap
    origin = settings.SITE_BASE_URL.rstrip('/')
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
        ' xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]

    for name, changefreq, priority in STATIC_PAGES:
        paths = _localized_paths(name)
        alts = _alternates(origin, paths)
        for code in LANGS:
            out.append('  <url>')
            out.append('    <loc>%s%s</loc>' % (origin, escape(paths[code])))
            out.append(alts)
            out.append('    <changefreq>%s</changefreq>' % changefreq)
            out.append('    <priority>%s</priority>' % priority)
            out.append('  </url>')

    for product in Product.objects.all().order_by('pk'):
        paths = _localized_paths('product_detail', [product.pk])
        alts = _alternates(origin, paths)
        lastmod = product.updated_at.strftime('%Y-%m-%d') if product.updated_at else ''
        for code in LANGS:
            out.append('  <url>')
            out.append('    <loc>%s%s</loc>' % (origin, escape(paths[code])))
            out.append(alts)
            if lastmod:
                out.append('    <lastmod>%s</lastmod>' % lastmod)
            out.append('    <changefreq>monthly</changefreq>')
            out.append('    <priority>0.7</priority>')
            out.append('  </url>')

    out.append('</urlset>')
    return '\n'.join(out)
