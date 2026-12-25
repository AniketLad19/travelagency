# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('my-enquiries/', views.my_enquiries_view, name='my_enquiries'),
    path('about/', views.about_view, name='about'),
    path('blog/', views.blog_view, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail_view, name='blog_detail'),
    path('contact/', views.contact_view, name='contact'),
    path('ops-desk/blog/', views.manage_blog_list_view, name='manage_blog_list'),
    path('ops-desk/blog/add/', views.manage_blog_add_view, name='manage_blog_add'),
    path('ops-desk/blog/<slug:slug>/edit/', views.manage_blog_edit_view, name='manage_blog_edit'),
    path('ops-desk/blog/<slug:slug>/delete/', views.manage_blog_delete_view, name='manage_blog_delete'),
    path('faq/', views.faq_view, name='faq'),
    path('ops-desk/site-faqs/', views.manage_sitefaq_list_view, name='manage_sitefaq_list'),
    path('ops-desk/site-faqs/<int:faq_id>/delete/', views.manage_sitefaq_delete_view, name='manage_sitefaq_delete'),
]