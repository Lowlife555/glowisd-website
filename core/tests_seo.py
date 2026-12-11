"""V0.16.0 三语独立 URL 的护栏测试。

这几条测试守的是「同一页面三种语言必须各有独立地址、互相 hreflang 指向」——
改动前语言靠 cookie/Accept-Language 协商，Googlebot 不带该请求头，只能抓到英文一份，
导致中文与阿语内容在搜索引擎里等于不存在。
"""
from django.test import TestCase


class LanguageUrlTests(TestCase):
    def test_default_language_is_chinese(self):
        html = self.client.get('/').content.decode('utf-8')
        self.assertIn('<html lang="zh"', html)
        self.assertIn('rel="canonical" href="https://glowisd.cn/"', html)

    def test_english_prefix(self):
        html = self.client.get('/en/').content.decode('utf-8')
        self.assertIn('<html lang="en"', html)
        self.assertIn('rel="canonical" href="https://glowisd.cn/en/"', html)

    def test_arabic_prefix_is_rtl(self):
        html = self.client.get('/ar/').content.decode('utf-8')
        self.assertIn('<html lang="ar"', html)
        self.assertIn('dir="rtl"', html)

    def test_hreflang_points_to_all_three(self):
        html = self.client.get('/en/factory/').content.decode('utf-8')
        for expected in (
            '<link rel="alternate" hreflang="zh-Hans" href="https://glowisd.cn/factory/">',
            '<link rel="alternate" hreflang="en" href="https://glowisd.cn/en/factory/">',
            '<link rel="alternate" hreflang="ar" href="https://glowisd.cn/ar/factory/">',
            '<link rel="alternate" hreflang="x-default" href="https://glowisd.cn/factory/">',
        ):
            self.assertIn(expected, html)

    def test_first_visit_english_browser_redirects_to_prefix(self):
        resp = self.client.get('/', HTTP_ACCEPT_LANGUAGE='en-GB,en;q=0.9')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp['Location'], '/en/')

    def test_first_visit_arabic_browser_redirects_to_prefix(self):
        resp = self.client.get('/factory/', HTTP_ACCEPT_LANGUAGE='ar-SA,ar;q=0.9')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp['Location'], '/ar/factory/')

    def test_chosen_language_is_not_redirected(self):
        resp = self.client.get('/', HTTP_ACCEPT_LANGUAGE='en-GB', HTTP_COOKIE='lang_chosen=1')
        self.assertEqual(resp.status_code, 200)

    def test_vary_header_declares_language_and_cookie(self):
        resp = self.client.get('/')
        vary = resp.headers.get('Vary', '')
        self.assertIn('Accept-Language', vary)
        self.assertIn('Cookie', vary)

    def test_sitemap_has_three_languages_and_alternates(self):
        body = self.client.get('/sitemap.xml').content.decode('utf-8')
        urls = body.count('<url>')
        links = body.count('xhtml:link')
        self.assertGreater(urls, 0)
        # 每个 <url> 带 4 条 alternate（三语 + x-default）
        self.assertEqual(links, urls * 4)
        self.assertIn('<loc>https://glowisd.cn/en/</loc>', body)
        self.assertIn('<loc>https://glowisd.cn/ar/</loc>', body)

    def test_legacy_pages_do_not_render_three_languages_on_one_url(self):
        """同一条前缀 URL 只能有一种语言（防止语言协商悄悄回归）。"""
        zh = self.client.get('/').content.decode('utf-8')
        en = self.client.get('/en/').content.decode('utf-8')
        self.assertIn('<html lang="zh"', zh)
        self.assertNotIn('<html lang="en"', zh)
        self.assertIn('<html lang="en"', en)

