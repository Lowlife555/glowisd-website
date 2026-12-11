from django.urls import path

from . import views

# 注意：stripe_webhook 的路由定义在 config/urls.py 的根路径下（不参与语言前缀），
# 这里不要再注册一次，否则 reverse('stripe_webhook') 会解析到带语言前缀的地址。
urlpatterns = [
    path('pay/<int:pk>/', views.payment_start, name='payment_start'),
    path('pay/success/<str:order_no>/', views.payment_success, name='payment_success'),
    path('pay/cancel/<str:order_no>/', views.payment_cancel, name='payment_cancel'),
]
