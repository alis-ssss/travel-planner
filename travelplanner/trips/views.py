from django.http import HttpResponse, HttpResponseNotFound
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.db import models
from .models import Route, Category, RouteCategory

menu = [
    {'title': 'Главная', 'url_name': 'home'},
    {'title': 'Маршруты', 'url_name': 'routes_list'},
    {'title': 'О сайте', 'url_name': 'about'},
    {'title': 'Контакты', 'url_name': 'contact'},
]

def index(request):
    routes = Route.published.all()[:6]
    data = {
        'title': 'ТурПлан - Планировщик маршрутов',
        'menu': menu,
        'routes': routes,
        'cat_selected': None,
    }
    return render(request, 'trips/index.html', context=data)

def routes_list(request):
    routes = Route.published.all()
    data = {
        'title': 'Все маршруты',
        'menu': menu,
        'routes': routes,
        'cat_selected': None,
    }
    return render(request, 'trips/index.html', context=data)

def route_detail(request, route_slug):
    route = get_object_or_404(Route.published, slug=route_slug)
    data = {
        'title': route.name,
        'menu': menu,
        'route': route,
        'cat_selected': None,
    }
    return render(request, 'trips/route_detail.html', context=data)

def route_detail_by_id(request, route_id):
    route = get_object_or_404(Route.published, id=route_id)
    return redirect(route.get_absolute_url())

def show_category(request, cat_slug):
    category = get_object_or_404(Category, slug=cat_slug)
    route_categories = RouteCategory.objects.filter(category=category)
    routes = [rc.route for rc in route_categories if rc.route.status == Route.Status.PUBLISHED]
    data = {
        'title': f'Маршруты: {category.name}',
        'menu': menu,
        'routes': routes,
        'cat_selected': category.id,
    }
    return render(request, 'trips/index.html', context=data)

def show_category_by_id(request, cat_id):
    category = get_object_or_404(Category, id=cat_id)
    return redirect('category', cat_slug=category.slug)

def optimize_route(request, route_slug):
    route = get_object_or_404(Route.published, slug=route_slug)
    optimized_route = {
        'id': route.id,
        'name': f"{route.name} (оптимизированный)",
        'slug': f"{route.slug}-optimized",
        'start_point': route.start_point,
        'end_point': route.end_point,
        'distance_km': round(route.distance_km * 0.9, 1),
        'estimated_time_min': int(route.estimated_time_min * 0.75),
        'description': f"✨ Оптимизированная версия маршрута!\n\n{route.description}",
        'is_optimized': True,
    }
    data = {
        'title': f'Оптимизация: {route.name}',
        'menu': menu,
        'route': optimized_route,
        'cat_selected': None,
        'optimized': True,
    }
    return render(request, 'trips/route_detail.html', context=data)

def search_routes(request):
    query = request.GET.get('q', '').strip()
    if query:
        routes = Route.published.filter(
            models.Q(name__icontains=query) |
            models.Q(description__icontains=query)
        )
    else:
        routes = []
    
    html = f'<h1>Поиск маршрутов</h1>'
    html += f'<p>Запрос: "{query}"</p>'
    html += f'<p>Найдено: {len(routes)}</p>'
    html += '<ul>'
    for route in routes:
        html += f'<li><a href="{route.get_absolute_url()}">{route.name}</a> — {route.distance_km} км</li>'
    html += '</ul>'
    html += '<p><a href="/">Вернуться на главную</a></p>'
    return HttpResponse(html)

def about(request):
    total_routes = Route.published.count()
    total_distance = Route.published.aggregate(sum=models.Sum('distance_km'))['sum'] or 0
    categories_count = Category.objects.count()
    data = {
        'title': 'О сайте',
        'menu': menu,
        'stats': {
            'routes': total_routes,
            'distance': total_distance,
            'categories': categories_count,
        },
        'cat_selected': None,
    }
    return render(request, 'trips/about.html', context=data)

def contact(request):
    data = {
        'title': 'Контакты',
        'menu': menu,
        'cat_selected': None,
    }
    return render(request, 'trips/contact.html', context=data)

def page_not_found(request, exception):
    return HttpResponseNotFound("""
    <h1>Страница не найдена</h1>
    <p>Маршрут с таким адресом не существует.</p>
    <p><a href="/">Вернуться на главную</a></p>
    """)

def optimize_route_by_id(request, route_id):
    """Редирект с ID на slug для оптимизации"""
    route = get_object_or_404(Route.published, id=route_id)
    return redirect('optimize_route', route_slug=route.slug)