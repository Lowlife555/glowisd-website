"""页面级 SEO 文案（V0.16.0）。

改动前的两个问题：
1. 所有页面共用 base.html 里同一条 meta description（重复内容，搜索引擎不喜）；
2. 没有 canonical / hreflang / og:*，微信转发无缩略图与标题。

这里按「页面 × 语言」集中维护 title 与 description，模板只负责渲染；
产品详情页用产品自身的名称与描述（三语都有字段）。
"""
from django.urls import reverse
from django.utils import translation

LANGS = ('zh', 'en', 'ar')
PREFIX = {'zh': '', 'en': '/en', 'ar': '/ar'}
HREFLANG = {'zh': 'zh-Hans', 'en': 'en', 'ar': 'ar'}

#: page key → lang → (title, description)
SEO = {
    'home': {
        'zh': (
            'Glowisd — 摊铺机传感器与工程机械电控配件制造',
            '常州 Glowisd 专注摊铺机、压路机、铣刨机传感器与电控配件：传感器、线束、'
            '操控手柄、显示仪表、接线盒与整机配套，支持 OEM/ODM 定制与小批量打样。',
        ),
        'en': (
            'Glowisd — Paver Sensors & Construction Machinery Control Parts',
            'CZ Glowisd manufactures sensors, wiring harnesses, control handles, displays '
            'and junction boxes for asphalt pavers, road rollers and milling machines. '
            'OEM/ODM customization and small-batch prototyping supported.',
        ),
        'ar': (
            'Glowisd — مستشعرات آلات الرصف وقطع التحكم للمعدات الإنشائية',
            'تصنع Glowisd المستشعرات وأسلاك التوصيل ومقابض التحكم وشاشات العرض وصناديق '
            'التوصيل لآلات رصف الطرق والمداحل وآلات التفريز، مع دعم التخصيص OEM/ODM.',
        ),
    },
    'product_list': {
        'zh': (
            '产品中心 — 摊铺机 / 压路机 / 铣刨机配件 | Glowisd',
            '浏览 Glowisd 全系工程机械配件：摊铺机传感器、找平梁、操控手柄、显示仪表、'
            '线束与接线盒，按机型与工序分类，可按件号或型号询价。',
        ),
        'en': (
            'Products — Paver, Road Roller & Milling Machine Parts | Glowisd',
            'Browse Glowisd construction machinery parts: paver sensors, leveling beams, '
            'control handles, displays, harnesses and junction boxes, organised by machine '
            'and process. Inquire by part number or model.',
        ),
        'ar': (
            'المنتجات — قطع غيار آلات الرصف والمداحل والتفريز | Glowisd',
            'تصفح قطع غيار Glowisd: مستشعرات آلات الرصف، عوارض التسوية، مقابض التحكم، '
            'شاشات العرض، أسلاك التوصيل وصناديق التوصيل، مصنفة حسب الآلة والعملية.',
        ),
    },
    'factory': {
        'zh': (
            '工厂介绍 — 常州 500 ㎡ · 6 条产线 | Glowisd',
            '常州工厂 500 ㎡、6 条产线、月产能 126 套，覆盖来料检验、SMT 与线束、装配、'
            '标定、老化与检测、包装发运六道工序。',
        ),
        'en': (
            'Our Factory — 500 m², 6 production lines in Changzhou | Glowisd',
            'A 500 m² factory in Changzhou with 6 production lines and 126 units per month, '
            'covering incoming inspection, SMT and harness, assembly, calibration, '
            'burn-in testing and packing.',
        ),
        'ar': (
            'مصنعنا — 500 م² و6 خطوط إنتاج في تشانغتشو | Glowisd',
            'مصنع بمساحة 500 م² و6 خطوط إنتاج وبطاقة 126 وحدة شهريًا، يغطي فحص الواردات '
            'وتركيب SMT والأسلاك والتجميع والمعايرة واختبارات الشيخوخة والتغليف.',
        ),
    },
    'custom': {
        'zh': (
            '定制服务 — OEM / ODM 传感器与线束 | Glowisd',
            '按图纸或样件开发传感器、线束与控制面板，支持小批量打样、三语技术资料与'
            '原厂级标识，从选型评审到批量交付由同一组工程师跟到底。',
        ),
        'en': (
            'Customization — OEM / ODM Sensors & Harnesses | Glowisd',
            'Custom sensors, wiring harnesses and control panels built from drawings or '
            'samples: small-batch prototyping, trilingual documentation and OEM-grade '
            'marking, handled end to end by one engineering team.',
        ),
        'ar': (
            'خدمات التخصيص — مستشعرات وأسلاك OEM / ODM | Glowisd',
            'تصميم وتصنيع مستشعرات وأسلاك ولوحات تحكم حسب الرسومات أو العينات، مع نماذج '
            'أولية بكميات صغيرة ووثائق بثلاث لغات ووسم بمستوى المصنع الأصلي.',
        ),
    },
    'contact': {
        'zh': (
            '联系我们 — 询价与技术咨询 | Glowisd',
            '提交询价单或直接联系 Glowisd 销售与工程团队，24 小时内回复型号适配、报价与交期。',
        ),
        'en': (
            'Contact & Inquiry — Glowisd',
            'Send an inquiry or reach the Glowisd sales and engineering team: model fitment, '
            'quotation and lead time answered within 24 hours.',
        ),
        'ar': (
            'اتصل بنا — طلب عرض سعر واستشارة فنية | Glowisd',
            'أرسل طلب عرض سعر أو تواصل مع فريق Glowisd: نجيب خلال 24 ساعة عن التوافق '
            'مع الموديل والسعر ومدة التسليم.',
        ),
    },
}

#: 产品详情页的兜底文案（产品本身字段为空时使用）
PRODUCT_FALLBACK = {
    'zh': ('工程机械配件 — Glowisd', '摊铺机、压路机、铣刨机配件，支持按件号询价与 OEM 定制。'),
    'en': ('Construction Machinery Parts — Glowisd',
           'Paver, road roller and milling machine parts. Inquire by part number or OEM spec.'),
    'ar': ('قطع غيار آلات الإنشاءات — Glowisd',
           'قطع غيار لآلات الرصف والمداحل والتفريز، مع إمكانية الاستفسار برقم القطعة.'),
}


def _product_name(product, lang):
    """产品名：Product 模型字段是 part_name / part_name_en / part_name_ar。"""
    if lang == 'en':
        return product.part_name_en or product.part_name or product.sku
    if lang == 'ar':
        return product.part_name_ar or product.part_name_en or product.part_name or product.sku
    return product.part_name or product.sku


def page_seo(request, lang, page, product=None):
    """返回 {'seo_title', 'seo_desc'}，产品详情页优先用产品字段。"""
    if page == 'product':
        if product is None:
            return {'seo_title': PRODUCT_FALLBACK[lang][0], 'seo_desc': PRODUCT_FALLBACK[lang][1]}
        name = _product_name(product, lang)
        desc = {
            'zh': product.description,
            'en': product.description_en,
            'ar': product.description_ar,
        }.get(lang) or ''
        desc = ' '.join(desc.split())[:150]
        if not desc:
            desc = PRODUCT_FALLBACK[lang][1]
        return {'seo_title': '%s — Glowisd' % name, 'seo_desc': desc}

    title, desc = SEO.get(page, SEO['home'])[lang]
    return {'seo_title': title, 'seo_desc': desc}


def language_links(request, lang):
    """同一页面的三语地址（hreflang 用），基于当前路径去掉语言前缀后重建。"""
    from django.conf import settings

    path = request.path
    for prefix in ('/en', '/ar'):
        if path == prefix:
            path = '/'
            break
        if path.startswith(prefix + '/'):
            path = path[len(prefix):]
            break

    base = settings.SITE_BASE_URL.rstrip('/')
    links = []
    for code in LANGS:
        links.append({
            'code': code,
            'hreflang': HREFLANG[code],
            'url': base + PREFIX[code] + path,
        })
    x_default = next(l['url'] for l in links if l['code'] == 'zh')
    return links, x_default


def canonical_url(request):
    """规范地址：归一到 SITE_BASE_URL（不看 Host，避免缓存/健康检查污染），去掉查询串。"""
    from django.conf import settings

    return settings.SITE_BASE_URL.rstrip('/') + request.path
