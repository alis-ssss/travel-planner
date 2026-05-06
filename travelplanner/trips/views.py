from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, HttpResponseNotFound
from django.db import models
from django.core.paginator import Paginator
from .models import Route, Category, TagPost, UploadedFile
from .forms import AddRouteForm, UploadFileForm, SearchForm

menu = [
    {'title': 'Главная', 'url_name': 'home'},
    {'title': 'Маршруты', 'url_name': 'routes_list'},
    {'title': 'Добавить маршрут', 'url_name': 'add_route'},
    {'title': 'Поиск', 'url_name': 'search'},  
    {'title': 'О сайте', 'url_name': 'about'},
    {'title': 'Контакты', 'url_name': 'contact'},
]

def index(request):
    routes = Route.published.all()[:6]
    search_form = SearchForm()
    data = {
        'title': 'ТурПлан - Планировщик маршрутов',
        'menu': menu,
        'routes': routes,
        'search_form': search_form,
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/index.html', context=data)

def routes_list(request):
    routes = Route.published.all()
    
    # Пагинация
    paginator = Paginator(routes, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    data = {
        'title': 'Все маршруты',
        'menu': menu,
        'routes': page_obj,
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/routes_list.html', context=data)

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
    paginator = Paginator(routes, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    data = {
        'title': f'Категория: {category.name}',
        'menu': menu,
        'routes': page_obj,
        'cat_selected': category.id,
        'tag_selected': None,
    }
    return render(request, 'trips/routes_list.html', context=data)

def show_tag_routes(request, tag_slug):
    tag = get_object_or_404(TagPost, slug=tag_slug)
    routes = tag.routes.filter(status=Route.Status.PUBLISHED)
    paginator = Paginator(routes, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    data = {
        'title': f'Тег: {tag.tag}',
        'menu': menu,
        'routes': page_obj,
        'cat_selected': None,
        'tag_selected': tag.id,
    }
    return render(request, 'trips/routes_list.html', context=data)

def add_route(request):
    if request.method == 'POST':
        form = AddRouteForm(request.POST, request.FILES)
        if form.is_valid():
            route = form.save(commit=False)
            route.status = Route.Status.PUBLISHED
            route.save()
            form.save_m2m()  # Сохраняем связи many-to-many (теги)
            return redirect('route_detail', route_slug=route.slug)
    else:
        form = AddRouteForm()
    
    data = {
        'title': 'Добавление маршрута',
        'menu': menu,
        'form': form,
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/add_route.html', context=data)

def upload_file(request):
    uploaded_files = UploadedFile.objects.all()[:10]
    
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = UploadedFile(
                file=request.FILES['file'],
                description=form.cleaned_data['description']
            )
            uploaded_file.save()
            return redirect('upload_file')
    else:
        form = UploadFileForm()
    
    data = {
        'title': 'Загрузка файлов',
        'menu': menu,
        'form': form,
        'files': uploaded_files,
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/upload.html', context=data)

def search_routes(request):
    form = SearchForm(request.GET)
    routes = Route.published.all()
    
    if form.is_valid():
        query = form.cleaned_data.get('query')
        min_distance = form.cleaned_data.get('min_distance')
        max_distance = form.cleaned_data.get('max_distance')
        route_type = form.cleaned_data.get('route_type')
        min_difficulty = form.cleaned_data.get('min_difficulty')
        
        if query:
            routes = routes.filter(
                models.Q(name__icontains=query) |
                models.Q(description__icontains=query) |
                models.Q(start_point__icontains=query) |
                models.Q(end_point__icontains=query)
            )
        if min_distance:
            routes = routes.filter(distance_km__gte=min_distance)
        if max_distance:
            routes = routes.filter(distance_km__lte=max_distance)
        if route_type:
            routes = routes.filter(route_type=route_type)
        if min_difficulty:
            routes = routes.filter(difficulty__gte=min_difficulty)
    
    data = {
        'title': 'Поиск маршрутов',
        'menu': menu,
        'routes': routes,
        'search_form': form,
        'cat_selected': None,
        'tag_selected': None,
    }
    return render(request, 'trips/search.html', context=data)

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
            'distance': round(total_distance, 1),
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
        'difficulty': max(1, route.difficulty - 1),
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

def page_not_found(request, exception):
    return HttpResponseNotFound("""
    <h1>Страница не найдена</h1>
    <p>Маршрут с таким адресом не существует.</p>
    <p><a href="/">Вернуться на главную</a></p>
    """)