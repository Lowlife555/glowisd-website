"""模板上下文：语言（由 URL 前缀决定）+ 站点设置单例 + 页面级 SEO。"""
from django.conf import settings
from django.utils import translation


def get_lang(request):
    """语言归一化：URL 前缀激活的 Django 语言 → 模板用的 zh / en / ar。

    V0.16.0 起语言由 URL 决定（/ 中文、/en/ 英文、/ar/ 阿语），
    不再读 cookie / Accept-Language —— 否则同一 URL 会返回三种内容，
    搜索引擎无法分别收录。cookie 只在「首次访问跳转」时作为用户偏好记忆。
    """
    code = (translation.get_language() or settings.LANGUAGE_CODE).lower()
    if code.startswith('ar'):
        return 'ar'
    if code.startswith('en'):
        return 'en'
    return 'zh'


def is_bot(request):
    """粗判搜索引擎爬虫：弹窗对爬虫不显示，避免影响收录。"""
    ua = (request.META.get('HTTP_USER_AGENT') or '').lower()
    tokens = ('bot', 'spider', 'crawler', 'slurp', 'baiduspider', 'bingpreview', 'yandex')
    return any(t in ua for t in tokens)


def lang_context(request):
    """语言 + 是否展示「首次进入语言选择弹窗」。

    弹窗仅当 cookie 里没有 lang_chosen 且访问者不是爬虫时显示；
    用户选择或关闭后写入 lang_chosen（1 年），之后不再出现。
    """
    lang = get_lang(request)
    chosen = request.COOKIES.get('lang_chosen') == '1'
    return {
        'lang': lang,
        'show_lang_modal': (not chosen) and (not is_bot(request)),
    }


def site_settings(request):
    """向前台模板提供 site_settings 全局变量（单例，不存在时自动创建 pk=1）+ 站点版本（cache busting）。"""
    from django.conf import settings
    from core.models import SiteSettings
    return {
        'site_settings': SiteSettings.load(),
        'site_version': getattr(settings, 'SITE_VERSION', '0.0.0'),
    }


def site_images(request):
    """向前台模板提供 site_images：{key: SiteImage}，仅含后台已上传图片的槽位。

    模板用法：{% if site_images.factory_hero %} 用 {{ site_images.factory_hero.image.url }}，
    否则回退占位图。后台「站点图片」上传即替换，无需改代码（V0.7.3）。

    另提供 has_workshop_photos：4 张车间照片是否有任意一张（V0.14.1）。
    工厂页「车间一瞥」整段在没图时整段隐藏——否则前台会出现占位方块和
    "照片为占位图，正式上线前请替换"这类内部提示，等于把待办事项展示给客户。
    """
    from core.models import SiteImage
    images = SiteImage.get_map()
    has_workshop = any(key in images for key in ('workshop_1', 'workshop_2', 'workshop_3', 'workshop_4'))
    return {'site_images': images, 'has_workshop_photos': has_workshop}


def pricing_flags(request):
    """向前台模板提供 show_prices：后台「收款设置 → 前台显示价格」一键开关（V0.11.0）。"""
    from payments.models import PaymentSettings
    return {'show_prices': PaymentSettings.prices_visible()}


def seo(request):
    """页面级 SEO：canonical、hreflang 三语互指、og:*、每页唯一的 title/description。

    产品详情页从 URL 取 pk 查产品名与描述（整页缓存会吸收这次查询）。
    """
    from .seo import canonical_url, language_links, page_seo

    lang = get_lang(request)
    match = getattr(request, 'resolver_match', None)
    url_name = match.url_name if match else ''

    product = None
    if url_name == 'product_detail':
        from products.models import Product
        pk = (match.kwargs or {}).get('pk')
        product = Product.objects.filter(pk=pk).only(
            'part_name', 'part_name_en', 'part_name_ar', 'sku',
            'description', 'description_en', 'description_ar'
        ).first()
        page = 'product'
    elif url_name in ('home', 'product_list', 'factory', 'custom', 'contact'):
        page = url_name
    else:
        page = 'home'

    ctx = page_seo(request, lang, page, product)
    links, x_default = language_links(request, lang)
    ctx.update({
        'hreflang_links': links,
        'x_default_url': x_default,
        'canonical_url': canonical_url(request),
        'site_base_url': settings.SITE_BASE_URL,
        'og_locale': {'zh': 'zh_CN', 'en': 'en_US', 'ar': 'ar_SA'}[lang],
    })
    return ctx


def nav_categories(request):
    """导航「产品」二级菜单的分类列表（V0.13.0）。

    只取有产品的可见分类（排除未分类），按后台排序（sort_order）输出，
    供下拉面板渲染缩略图 + 名称 + 数量。当前台分类很少时面板自动变矮。
    """
    from django.db.models import Count

    from products.models import Category

    qs = (
        Category.objects
        .annotate(nav_count=Count('products'))
        .filter(nav_count__gt=0)
        .exclude(slug='uncategorized')
        .order_by('sort_order', 'name')
    )
    return {'nav_categories': list(qs)}
