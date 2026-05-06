from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('routes/', views.routes_list, name='routes_list'),
    path('route/<int:route_id>/', views.route_detail, name='route_detail'),
    path('route/<slug:route_slug>/', views.route_detail_slug, name='route_detail_slug'),
    path('category/<int:cat_id>/', views.show_category, name='category'),
    path('optimize/<int:route_id>/', views.optimize_route, name='optimize_route'),
    path('search/', views.search_routes, name='search'),
    path('old-routes/', views.old_routes_redirect, name='old_routes'),
]