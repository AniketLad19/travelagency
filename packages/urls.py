from django.urls import path
from . import views
print("URLS LOADED FROM:", __file__)

urlpatterns = [
    path('domestic/', views.domestic_tours_view, name='domestic_tours'),
    path('domestic/<slug:slug>/', views.package_detail_view, name='package_detail'),
    path('domestic/<slug:slug>/enquire/', views.enquiry_create_view, name='enquiry_form'),
    path('domestic/<slug:slug>/configure/', views.package_configure_view, name='package_configure'),
    path('enquiry/thank-you/', views.enquiry_thank_you_view, name='enquiry_thank_you'),
    path('domestic/<slug:slug>/live-price/', views.get_live_price_view, name='get_live_price'),
    

    # Admin dashboard — non-standard path per security spec
    path('ops-desk/', views.manage_dashboard_view, name='manage_dashboard'),
    path('ops-desk/add/', views.manage_package_add_view, name='manage_package_add'),
    path('ops-desk/<slug:slug>/edit/', views.manage_package_edit_view, name='manage_package_edit'),
    path('ops-desk/<slug:slug>/delete/', views.manage_package_delete_view, name='manage_package_delete'),
    path('ops-desk/<slug:slug>/images/', views.manage_package_images_view, name='manage_package_images'),
    path('ops-desk/image/<int:image_id>/delete/', views.manage_image_delete_view, name='manage_image_delete'),
    path('ops-desk/enquiries/', views.manage_enquiry_list_view, name='manage_enquiry_list'),
    path('ops-desk/enquiries/<int:enquiry_id>/', views.manage_enquiry_detail_view, name='manage_enquiry_detail'),
    path('ops-desk/enquiries/<int:enquiry_id>/status/<str:new_status>/', views.manage_enquiry_quick_status_view, name='manage_enquiry_quick_status'),
    path('ops-desk/<slug:slug>/pricing/', views.manage_pricing_upload_view, name='manage_pricing_upload'),
    path('ops-desk/<slug:slug>/faqs/', views.manage_package_faqs_view, name='manage_package_faqs'),
    path('ops-desk/faq/<int:faq_id>/delete/', views.manage_faq_delete_view, name='manage_faq_delete'),

    path('pay/<int:enquiry_id>/initiate/', views.initiate_payment_view, name='initiate_payment'),
    path('pay/return/<int:enquiry_id>/', views.payment_return_view, name='payment_return'),
    path('pay/callback/', views.payment_callback_view, name='payment_callback'),

    path('pay/<int:enquiry_id>/mock/success/', views.mock_payment_success_view, name='mock_payment_success'),
    path('pay/<int:enquiry_id>/mock/failure/', views.mock_payment_failure_view, name='mock_payment_failure'),
]
print("URL NAMES LOADED:", [p.name for p in urlpatterns])