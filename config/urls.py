"""根路由（V0.16.0：三语独立 URL）。

设计要点：
- 前台页面全部挂在 ``i18n_patterns`` 下，默认语言（zh-hans）不带前缀，
  英文 ``/en/``、阿语 ``/ar/`` 各自独立 URL —— 搜索引擎才能分别收录三种语言；
- 后台 ``/admin/``、``sitemap.xml``、``robots.txt``、``favicon.ico`` 与
  Stripe webhook 留在根路径，不参与语言前缀（webhook 地址必须稳定）；
- ``{% url %}`` 在 i18n_patterns 下会按当前激活语言自动加前缀，模板无需改动。
"""
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from core import views as core_views
from payments import views as payment_views

urlpatterns = [
    # 浏览器默认请求 /favicon.ico（不读 link 标签）→ 重定向到静态 favicon，消除 404 噪音
    path('favicon.ico', RedirectView.as_view(url='/static/favicon.ico', permanent=True)),
    # SEO：搜索引擎收录入口（robots.txt 中声明 Sitemap 地址）
    path('sitemap.xml', core_views.sitemap_xml, name='sitemap'),
    path('admin/', admin.site.urls),
    # Stripe webhook 不参与语言前缀：支付平台回调地址必须固定
    path('pay/webhook/stripe/', payment_views.stripe_webhook, name='stripe_webhook'),
]

urlpatterns += i18n_patterns(
    path('', include('core.urls')),
    path('', include('products.urls')),
    path('', include('payments.urls')),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
