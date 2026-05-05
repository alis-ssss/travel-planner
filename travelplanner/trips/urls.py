from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('routes/', views.routes_list, name='routes_list'),
    path('routes/<int:route_id>/', views.route_detail, name='route_detail'),
    path('routes/<slug:route_slug>/', views.route_detail_slug, name='route_detail_slug'),
    path('search/', views.search_routes, name='search'), 
    path('old-routes/', views.old_routes_redirect, name='old_routes'),
    path('optimize_redir/<str:start>/<str:end>/', views.optimize_with_redirect, name='optimize_redir'),
    re_path(r'^optimize/(?P<start>[A-Za-z0-9]+)/(?P<end>[A-Za-z0-9]+)/', views.optimize_route, name='optimize'),
]