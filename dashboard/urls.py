from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [

    # =========================
    # MAIN PAGES
    # =========================

    path('', views.auth_page, name='auth'),

    path('home/', views.home, name='home_page'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('datasets/', views.datasets, name='datasets'),

    path('ai-insights/', views.ai_insights_page, name='ai_insights'),

    path('auth/', views.auth_page, name='auth'),

    path('logout/', views.logout_view, name='logout'),


    # =========================
    # CSV + DATASET APIs
    # =========================

    path('upload-dataset/', views.upload_dataset, name='upload_dataset'),

    path('api/upload-csv/', views.upload_csv, name='upload_csv'),

    path('analyze/<int:id>/', views.analyze_dataset, name='analyze_dataset'),

    path('filter/', views.filter_data, name='filter_data'),

    path('download/<int:id>/', views.download_csv, name='download_csv'),

    path('ai/', views.ai_query, name='ai_query'),


    # =========================
    # CHART + INSIGHTS APIs
    # =========================

    path('chart/', views.chart_data, name='chart'),

    path('insights/', views.insights, name='insights'),

    path('ask/', views.ask, name='ask'),

    path('profile/', views.profile, name='profile'),

    path('upgrade-plan/', views.upgrade_plan, name='upgrade_plan'),

    path('edit-profile/', views.edit_profile, name='edit_profile'),

    path('activate-pro/', views.activate_pro, name='activate_pro'),

    path('activate-premium/', views.activate_premium, name='activate_premium'),

    path('saved-dashboards/', views.saved_dashboards, name='saved_dashboards'),

    path("checkout/pro/", views.checkout_pro, name="checkout_pro"),

    path("payment-success/pro/", views.payment_success_pro, name="payment_success_pro"),
    path("create-payment/", views.create_payment, name="create_payment"),
    path('activate-pro/', views.activate_pro, name='activate_pro'),
    path("save-payment/", views.save_payment, name="save_payment"),
    path('pro/', views.pro, name='pro'),

    path(
    "premium/",
    views.premium,
    name="premium"
),

path(
    'pro/',
    views.pro,
    name='pro'
),

path(
    'save-premium-payment/',
    views.save_premium_payment,
    name='save_premium_payment'
),

]
urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)