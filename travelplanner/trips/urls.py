from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('routes/', views.routes_list, name='routes_list'),
    path('route/<slug:route_slug>/', views.route_detail, name='route_detail'),
    path('route/id/<int:route_id>/', views.route_detail_by_id, name='route_detail_by_id'),
    path('category/<slug:cat_slug>/', views.show_category, name='category'),
    path('category/id/<int:cat_id>/', views.show_category_by_id, name='category_by_id'),
    path('optimize/<slug:route_slug>/', views.optimize_route, name='optimize_route'),
    path('search/', views.search_routes, name='search'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]