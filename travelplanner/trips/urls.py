from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('routes/', views.routes_list, name='routes_list'),
    path('route/<slug:route_slug>/', views.route_detail, name='route_detail'),
    path('category/<slug:cat_slug>/', views.show_category, name='category'),
    path('tag/<slug:tag_slug>/', views.show_tag_routes, name='tag'),
    path('add/', views.add_route, name='add_route'),
    path('upload/', views.upload_file, name='upload_file'),
    path('search/', views.search_routes, name='search'),
    path('optimize/<slug:route_slug>/', views.optimize_route, name='optimize_route'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('optimize/<slug:route_slug>/', views.optimize_route, name='optimize_route'),
    path('optimize/save/<slug:original_slug>/', views.save_optimized_route, name='save_optimized_route'),
]