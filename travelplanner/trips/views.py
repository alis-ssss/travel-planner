from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, HttpResponseNotFound
from django.db import models
from django.core.paginator import Paginator
from .models import Route, Category, TagPost, UploadedFile
from .forms import AddRouteForm, UploadFileForm, SearchForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required

menu = [
    {'title': 'Главная', 'url_name': 'home'},
    {'title': 'Маршруты', 'url_name': 'routes_list'},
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

def optimize_route(request, route_slug):
    route = get_object_or_404(Route.published, slug=route_slug)
    
    optimized_waypoints = []
    removed_points = []
    
    if route.waypoints:
        for wp in route.waypoints:
            should_keep = True
            
            if not wp.get('description') or len(wp.get('description', '')) < 20:
                should_keep = False
                removed_points.append(wp.get('name', 'Без названия'))
            
            if wp.get('stay_time', 60) < 30:
                should_keep = False
                if wp.get('name') not in removed_points:
                    removed_points.append(wp.get('name', 'Без названия'))
            
            if should_keep:
                wp_copy = wp.copy()
                wp_copy['optimized'] = True
                optimized_waypoints.append(wp_copy)
    else:
        optimized_waypoints = route.waypoints
    
    removed_count = len(route.waypoints) - len(optimized_waypoints) if route.waypoints else 0
    reduction_factor = 1 - (removed_count * 0.1)
    optimized_distance = round(route.distance_km * reduction_factor, 1)
    optimized_time = int(route.estimated_time_min * reduction_factor)
    
    optimized_route = {
        'id': route.id,
        'name': f"{route.name} (оптимизированный)",
        'slug': f"{route.slug}-optimized",
        'start_point': route.start_point,
        'end_point': route.end_point,
        'distance_km': optimized_distance,
        'estimated_time_min': optimized_time,
        'difficulty': max(1, route.difficulty - 1),
        'description': f"✨ Оптимизированная версия маршрута!\n\n" + 
                       f"🗑️ Удалённые точки: {', '.join(removed_points) if removed_points else 'нет'}\n\n" +
                       f"📊 Сохранено: {removed_count} остановок | " +
                       f"Расстояние: -{round(route.distance_km - optimized_distance, 1)} км | " +
                       f"Время: -{route.estimated_time_min - optimized_time} мин\n\n" +
                       route.description,
        'cat': route.cat,
        'waypoints': optimized_waypoints,
        'removed_points': removed_points,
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

def routes_list(request):
    routes = Route.published.all()
    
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

@login_required
def add_route(request):
    if request.method == 'POST':
        form = AddRouteForm(request.POST, request.FILES)
        if form.is_valid():
            route = form.save(commit=False)  
            route.status = Route.Status.PUBLISHED
            route.author = request.user     
            route.save()
            form.save_m2m()                 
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
    
    optimized_waypoints = []
    removed_points = []
    
    if route.waypoints:
        for wp in route.waypoints:
            should_keep = True
            
            if not wp.get('description') or len(wp.get('description', '')) < 20:
                should_keep = False
                removed_points.append(wp.get('name', 'Без названия'))
            
            if wp.get('stay_time', 60) < 30:
                should_keep = False
                if wp.get('name') not in removed_points:
                    removed_points.append(wp.get('name', 'Без названия'))
            
            if should_keep:
                wp_copy = wp.copy()
                wp_copy['order'] = len(optimized_waypoints) + 1
                optimized_waypoints.append(wp_copy)
    
    removed_count = len(route.waypoints) - len(optimized_waypoints) if route.waypoints else 0
    reduction_factor = 1 - (removed_count * 0.1)
    optimized_distance = round(route.distance_km * reduction_factor, 1)
    optimized_time = int(route.estimated_time_min * reduction_factor)
    
    request.session['optimized_route'] = {
        'name': f"{route.name} (оптимизированный)",
        'slug': f"{route.slug}-optimized-{request.user.id if request.user.is_authenticated else 'temp'}",
        'route_type': route.route_type,
        'start_point': route.start_point,
        'end_point': route.end_point,
        'distance_km': optimized_distance,
        'estimated_time_min': optimized_time,
        'difficulty': max(1, route.difficulty - 1),
        'description': f"✨ Оптимизированная версия маршрута!\n\n" + 
                       f"🗑️ Удалённые точки: {', '.join(removed_points) if removed_points else 'нет'}\n\n" +
                       f"📊 Сохранено: {removed_count} остановок | " +
                       f"Расстояние: -{round(route.distance_km - optimized_distance, 1)} км | " +
                       f"Время: -{route.estimated_time_min - optimized_time} мин\n\n" +
                       route.description,
        'cat_id': route.cat.id,
        'waypoints': optimized_waypoints,
        'removed_points': removed_points,
        'original_route_id': route.id,
    }
    
    optimized_route = {
        'id': route.id,
        'name': f"{route.name} (оптимизированный)",
        'slug': f"{route.slug}-optimized",
        'start_point': route.start_point,
        'end_point': route.end_point,
        'distance_km': optimized_distance,
        'estimated_time_min': optimized_time,
        'difficulty': max(1, route.difficulty - 1),
        'description': f"✨ Оптимизированная версия маршрута!\n\n" + 
                       f"🗑️ Удалённые точки: {', '.join(removed_points) if removed_points else 'нет'}\n\n" +
                       f"📊 Сохранено: {removed_count} остановок | " +
                       f"Расстояние: -{round(route.distance_km - optimized_distance, 1)} км | " +
                       f"Время: -{route.estimated_time_min - optimized_time} мин\n\n" +
                       route.description,
        'cat': route.cat,
        'waypoints': optimized_waypoints,
        'removed_points': removed_points,
        'is_optimized': True,
    }
    
    data = {
        'title': f'Оптимизация: {route.name}',
        'menu': menu,
        'route': optimized_route,
        'cat_selected': route.cat.id if route.cat else None,
        'tag_selected': None,
        'optimized': True,
        'can_save': True,  
    }
    return render(request, 'trips/route_detail.html', context=data)


def save_optimized_route(request, original_slug):
    """Сохраняет оптимизированный маршрут как новый маршрут"""
    optimized_data = request.session.get('optimized_route')
    
    if not optimized_data:
        messages.error(request, 'Нет данных для сохранения. Сначала выполните оптимизацию.')
        return redirect('route_detail', route_slug=original_slug)
    
    slug = optimized_data['slug']
    if Route.objects.filter(slug=slug).exists():
        slug = f"{slug}-{Route.objects.count() + 1}"
    
    new_route = Route.objects.create(
        name=optimized_data['name'],
        slug=slug,
        route_type=optimized_data['route_type'],
        start_point=optimized_data['start_point'],
        end_point=optimized_data['end_point'],
        distance_km=optimized_data['distance_km'],
        estimated_time_min=optimized_data['estimated_time_min'],
        difficulty=optimized_data['difficulty'],
        description=optimized_data['description'],
        status=Route.Status.PUBLISHED,
        cat_id=optimized_data['cat_id'],
        waypoints=optimized_data['waypoints'],
        original_route_id=optimized_data['original_route_id'],
        is_optimized_copy=True,
    )
    
    try:
        original_route = Route.objects.get(id=optimized_data['original_route_id'])
        new_route.tags.set(original_route.tags.all())
    except Route.DoesNotExist:
        pass
    
    del request.session['optimized_route']
    
    messages.success(request, f'✅ Оптимизированный маршрут "{new_route.name}" успешно сохранён!')
    return redirect('route_detail', route_slug=new_route.slug)

def page_not_found(request, exception):
    return HttpResponseNotFound("""
    <h1>Страница не найдена</h1>
    <p>Маршрут с таким адресом не существует.</p>
    <p><a href="/">Вернуться на главную</a></p>
    """)