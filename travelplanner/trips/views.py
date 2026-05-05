from django.shortcuts import render
from django.http import HttpResponse, HttpResponseNotFound, Http404
from django.shortcuts import redirect, reverse
from .models import Route

def index(request):
    return HttpResponse("<h1>Планировщик туристических маршрутов</h1><p>Добро пожаловать! Здесь вы сможете строить и оптимизировать маршруты.</p>")

def routes_list(request):
    routes = Route.objects.all()
    # Пока что выводим просто список в HTML (без шаблонов)
    html = "<h1>Список маршрутов</h1><ul>"
    for route in routes:
        html += f"<li>{route.name} — {route.distance_km} км</li>"
    html += "</ul>"
    return HttpResponse(html)

def route_detail(request, route_id):
    try:
        route = Route.objects.get(id=route_id)
    except Route.DoesNotExist:
        raise Http404("Маршрут не найден")
    return HttpResponse(f"<h1>Маршрут: {route.name}</h1><p>Начало: {route.start_point}<br>Конец: {route.end_point}<br>Расстояние: {route.distance_km} км</p>")

def route_detail_slug(request, route_slug):
    # Имитация поиска по slug (для демонстрации)
    return HttpResponse(f"<h1>Маршрут (slug: {route_slug})</h1><p>Информация о маршруте со строковым идентификатором.</p>")

def optimize_route(request, start, end):
    # Простейшая "оптимизация" — демонстрация параметров URL
    print(f"GET-параметры: {request.GET}")  # например, ?priority=time
    return HttpResponse(f"<h1>Оптимизация маршрута</h1><p>От: {start}<br>До: {end}<br>Выполняется поиск оптимального пути...</p>")

def search_routes(request):
    if request.GET:
        query = request.GET.get('q', '')
        return HttpResponse(f"<h1>Поиск маршрутов</h1><p>Запрос: {query}</p>")
    return HttpResponse("<h1>Поиск маршрутов</h1><p>Используйте параметр ?q=название</p>")

def route_detail(request, route_id):
    try:
        route = Route.objects.get(id=route_id)
    except Route.DoesNotExist:
        return HttpResponseNotFound("<h1>Ошибка 404</h1><p>Маршрут не найден</p>")
    return HttpResponse(f"<h1>{route.name}</h1><p>Расстояние: {route.distance_km} км</p>")

def page_not_found(request, exception):
    return HttpResponseNotFound("<h1>Страница не найдена</h1><p>Проверьте правильность URL</p>")

def old_routes_redirect(request):
    # Перенаправляем со старого адреса /old-routes на /routes/
    return redirect('routes_list', permanent=True)

def optimize_with_redirect(request, start, end):
    # Если параметры неоптимальны, перенаправляем на главную
    if start == end:
        return redirect('home')
    # Иначе показываем оптимизацию
    return HttpResponse(f"<h1>Оптимизация</h1><p>От {start} до {end}</p>")
