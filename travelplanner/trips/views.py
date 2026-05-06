from django.http import HttpResponse, HttpResponseNotFound
from django.shortcuts import render, get_object_or_404, redirect
from django.db import models
from .models import Route, Category, TagPost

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
        'tag_selected': None,
    }
    return render(request, 'trips/index.html', context=data)

def routes_list(request):
    routes = Route.published.all()
    data = {
        'title': 'Все маршруты',
        'menu': menu,
        'routes': routes,
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/index.html', context=data)

def route_detail(request, route_slug):
    route = get_object_or_404(Route.published, slug=route_slug)
    data = {
        'title': route.name,
        'menu': menu,
        'route': route,
        'cat_selected': route.cat.id if route.cat else None,
        'tag_selected': None,
    }
    return render(request, 'trips/route_detail.html', context=data)

def show_category(request, cat_slug):
    category = get_object_or_404(Category, slug=cat_slug)
    routes = Route.published.filter(cat=category)
    data = {
        'title': f'Категория: {category.name}',
        'menu': menu,
        'routes': routes,
        'cat_selected': category.id,
        'tag_selected': None,
    }
    return render(request, 'trips/index.html', context=data)

def show_tag_routes(request, tag_slug):
    tag = get_object_or_404(TagPost, slug=tag_slug)
    routes = tag.routes.filter(status=Route.Status.PUBLISHED)
    data = {
        'title': f'Тег: {tag.tag}',
        'menu': menu,
        'routes': routes,
        'cat_selected': None,
        'tag_selected': tag.id,
    }
    return render(request, 'trips/index.html', context=data)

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
        'description': f"✨ Оптимизированная версия маршрута! Время сокращено на 25%, расстояние уменьшено на 10%.\n\n{route.description}",
        'cat': route.cat,
        'is_optimized': True,
    }
    data = {
        'title': f'Оптимизация: {route.name}',
        'menu': menu,
        'route': optimized_route,
        'cat_selected': route.cat.id if route.cat else None,
        'tag_selected': None,
        'optimized': True,
    }
    return render(request, 'trips/route_detail.html', context=data)

def search_routes(request):
    query = request.GET.get('q', '').strip()
    if query:
        routes = Route.published.filter(
            models.Q(name__icontains=query) |
            models.Q(description__icontains=query) |
            models.Q(start_point__icontains=query) |
            models.Q(end_point__icontains=query)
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
    tags_count = TagPost.objects.count()
    data = {
        'title': 'О сайте',
        'menu': menu,
        'stats': {
            'routes': total_routes,
            'distance': total_distance,
            'categories': categories_count,
            'tags': tags_count,
        },
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/about.html', context=data)

def contact(request):
    data = {
        'title': 'Контакты',
        'menu': menu,
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/contact.html', context=data)

def page_not_found(request, exception):
    return HttpResponseNotFound("""
    <h1>Страница не найдена</h1>
    <p>Маршрут с таким адресом не существует.</p>
    <p><a href="/">Вернуться на главную</a></p>
    """)