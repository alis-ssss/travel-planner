from django.http import HttpResponse, HttpResponseNotFound
from django.shortcuts import render, redirect
from django.urls import reverse

# Меню сайта
menu = [
    {'title': 'Главная', 'url_name': 'home'},
    {'title': 'О сайте', 'url_name': 'about'},
    {'title': 'Контакты', 'url_name': 'contact'},
]

# Категории маршрутов
categories = [
    {'id': 1, 'name': 'Горные маршруты', 'slug': 'mountain'},
    {'id': 2, 'name': 'Прибрежные маршруты', 'slug': 'coastal'},
    {'id': 3, 'name': 'Городские маршруты', 'slug': 'urban'},
    {'id': 4, 'name': 'Лесные маршруты', 'slug': 'forest'},
]

# Маршруты (словари вместо БД)
routes_data = [
    {
        'id': 1,
        'name': 'Кольцо Байкала',
        'slug': 'baikal-ring',
        'start_point': 'Листвянка',
        'end_point': 'Листвянка',
        'distance_km': 120,
        'estimated_time_min': 240,
        'description': 'Кругобайкальская железная дорога — уникальный маршрут с видами на озеро Байкал. Протяжённость маршрута составляет 120 км, время в пути около 4 часов.',
        'is_published': True,
        'category_id': 1,
    },
    {
        'id': 2,
        'name': 'Золотое кольцо России',
        'slug': 'golden-ring',
        'start_point': 'Москва',
        'end_point': 'Москва',
        'distance_km': 750,
        'estimated_time_min': 3600,
        'description': 'Классический маршрут по древним городам России: Сергиев Посад, Переславль-Залесский, Ростов Великий, Ярославль, Кострома, Иваново, Суздаль, Владимир.',
        'is_published': True,
        'category_id': 3,
    },
    {
        'id': 3,
        'name': 'Крымское побережье',
        'slug': 'crimea-coast',
        'start_point': 'Севастополь',
        'end_point': 'Керчь',
        'distance_km': 320,
        'estimated_time_min': 480,
        'description': 'Маршрут вдоль черноморского побережья с остановками в живописных бухтах и городах: Балаклава, Ялта, Алушта, Судак, Феодосия.',
        'is_published': True,
        'category_id': 2,
    },
    {
        'id': 4,
        'name': 'Алтайский край',
        'slug': 'altai',
        'start_point': 'Горно-Алтайск',
        'end_point': 'Телецкое озеро',
        'distance_km': 250,
        'estimated_time_min': 300,
        'description': 'Путешествие по Чуйскому тракту с посещением горных перевалов и Телецкого озера. Один из самых живописных маршрутов России.',
        'is_published': False,
        'category_id': 1,
    },
    {
        'id': 5,
        'name': 'Карельские озёра',
        'slug': 'karelia-lakes',
        'start_point': 'Петрозаводск',
        'end_point': 'Кивач',
        'distance_km': 180,
        'estimated_time_min': 240,
        'description': 'Маршрут по карельским лесам и озёрам с посещением водопада Кивач и мраморного каньона Рускеала.',
        'is_published': True,
        'category_id': 4,
    },
    {
        'id': 6,
        'name': 'Москва-Питер на авто',
        'slug': 'msk-spb',
        'start_point': 'Москва',
        'end_point': 'Санкт-Петербург',
        'distance_km': 750,
        'estimated_time_min': 540,
        'description': 'Популярный маршрут по трассе М-11 «Нева». Время в пути около 9 часов. Остановки в Твери и Великом Новгороде.',
        'is_published': True,
        'category_id': 3,
    },
]

# Вспомогательные функции
def get_routes_by_category(cat_id):
    """Получить маршруты по категории"""
    return [r for r in routes_data if r['category_id'] == cat_id and r['is_published']]

def get_route_by_id(route_id):
    """Получить маршрут по ID"""
    for route in routes_data:
        if route['id'] == route_id:
            return route
    return None

def get_route_by_slug(slug):
    """Получить маршрут по slug"""
    for route in routes_data:
        if route['slug'] == slug:
            return route
    return None

def get_category_by_id(cat_id):
    """Получить категорию по ID"""
    for cat in categories:
        if cat['id'] == cat_id:
            return cat
    return None

# Представления
def index(request):
    """Главная страница — список всех опубликованных маршрутов"""
    published_routes = [r for r in routes_data if r['is_published']]
    data = {
        'title': 'ТурПлан - Планировщик маршрутов',
        'menu': menu,
        'routes': published_routes,
        'categories': categories,
        'cat_selected': 0,
    }
    return render(request, 'trips/index.html', context=data)

def about(request):
    """Страница 'О сайте'"""
    data = {
        'title': 'О сайте',
        'menu': menu,
        'categories': categories,
        'cat_selected': 0,
    }
    return render(request, 'trips/about.html', context=data)

def contact(request):
    """Страница контактов"""
    data = {
        'title': 'Контакты',
        'menu': menu,
        'categories': categories,
        'cat_selected': 0,
    }
    return render(request, 'trips/contact.html', context=data)

def routes_list(request):
    """Список всех маршрутов"""
    published_routes = [r for r in routes_data if r['is_published']]
    data = {
        'title': 'Все маршруты',
        'menu': menu,
        'routes': published_routes,
        'categories': categories,
        'cat_selected': 0,
    }
    return render(request, 'trips/index.html', context=data)

def route_detail(request, route_id):
    """Детальная страница маршрута (по ID)"""
    route = get_route_by_id(route_id)
    if not route or not route['is_published']:
        return HttpResponseNotFound('<h1>Маршрут не найден</h1>')
    
    data = {
        'title': route['name'],
        'menu': menu,
        'route': route,
        'categories': categories,
        'cat_selected': route['category_id'],
    }
    return render(request, 'trips/route_detail.html', context=data)

def route_detail_slug(request, route_slug):
    """Детальная страница маршрута (по slug)"""
    route = get_route_by_slug(route_slug)
    if not route or not route['is_published']:
        return HttpResponseNotFound('<h1>Маршрут не найден</h1>')
    
    data = {
        'title': route['name'],
        'menu': menu,
        'route': route,
        'categories': categories,
        'cat_selected': route['category_id'],
    }
    return render(request, 'trips/route_detail.html', context=data)

def show_category(request, cat_id):
    """Маршруты по категории"""
    category = get_category_by_id(cat_id)
    if not category:
        return HttpResponseNotFound('<h1>Категория не найдена</h1>')
    
    routes = get_routes_by_category(cat_id)
    data = {
        'title': f'Маршруты: {category["name"]}',
        'menu': menu,
        'routes': routes,
        'categories': categories,
        'cat_selected': cat_id,
    }
    return render(request, 'trips/index.html', context=data)

def optimize_route(request, route_id):
    """Оптимизация маршрута (демонстрация)"""
    route = get_route_by_id(route_id)
    if not route:
        return HttpResponseNotFound('<h1>Маршрут не найден</h1>')
    
    # Имитация оптимизации: уменьшаем время на 20%
    optimized_route = route.copy()
    optimized_route['estimated_time_min'] = int(route['estimated_time_min'] * 0.8)
    optimized_route['is_optimized'] = True
    
    data = {
        'title': f'Оптимизированный маршрут: {route["name"]}',
        'menu': menu,
        'route': optimized_route,
        'categories': categories,
        'cat_selected': route['category_id'],
        'optimized': True,
    }
    return render(request, 'trips/route_detail.html', context=data)

def search_routes(request):
    """Поиск маршрутов (GET-параметры)"""
    query = request.GET.get('q', '').strip()
    
    if query:
        routes = [r for r in routes_data if r['is_published'] and 
                  (query.lower() in r['name'].lower() or 
                   query.lower() in r['description'].lower())]
    else:
        routes = []
    
    html = f'<h1>Поиск маршрутов</h1>'
    html += f'<p>Запрос: "{query}"</p>'
    html += f'<p>Найдено: {len(routes)}</p>'
    html += '<ul>'
    for route in routes:
        html += f'<li><a href="/route/{route["id"]}/">{route["name"]}</a> — {route["distance_km"]} км</li>'
    html += '</ul>'
    html += '<p><a href="/">Вернуться на главную</a></p>'
    
    return HttpResponse(html)

def old_routes_redirect(request):
    """Редирект со старого адреса"""
    return redirect('routes_list', permanent=True)

def page_not_found(request, exception):
    """Страница 404"""
    return HttpResponseNotFound('<h1>Страница не найдена</h1><p>Проверьте правильность URL</p><p><a href="/">Вернуться на главную</a></p>')