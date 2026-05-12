from django.contrib import admin
from django.contrib import messages
from django.db.models import Count
from django.utils.safestring import mark_safe
from .models import Route, Category, TagPost, UploadedFile

@admin.action(description="Опубликовать выбранные маршруты")
def set_published(modeladmin, request, queryset):
    count = queryset.update(status=Route.Status.PUBLISHED)
    modeladmin.message_user(request, f"Опубликовано {count} маршрут(ов).")

@admin.action(description="Снять с публикации выбранные маршруты")
def set_draft(modeladmin, request, queryset):
    count = queryset.update(status=Route.Status.DRAFT)
    modeladmin.message_user(request, f"{count} маршрут(ов) сняты с публикации.", messages.WARNING)

class MarriedFilter(admin.SimpleListFilter):
    title = 'Семейный статус'
    parameter_name = 'family_status'
    
    def lookups(self, request, model_admin):
        return [
            ('family', 'Семейные'),
            ('solo', 'Одиночные'),
        ]
    
    def queryset(self, request, queryset):
        if self.value() == 'family':
            return queryset.filter(difficulty__gte=3)
        elif self.value() == 'solo':
            return queryset.filter(difficulty__lt=3)
        return queryset

@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'route_type', 'distance_km', 'difficulty', 'time_create', 'status', 'cat', 'has_waypoints', 'is_optimized_copy', 'brief_info')
    list_display_links = ('name',)
    list_editable = ('status',)
    list_filter = ('status', 'route_type', 'difficulty', 'cat', 'is_optimized_copy')
    search_fields = ['name', 'cat__name', 'description', 'start_point', 'end_point']
    list_per_page = 15
    actions = [set_published, set_draft]
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ['tags']
    readonly_fields = ('time_create', 'time_update', 'waypoints_preview', 'original_route_link')
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'route_type', 'description', 'status')
        }),
        ('Маршрут', {
            'fields': ('start_point', 'end_point', 'distance_km', 'estimated_time_min', 'difficulty')
        }),
        ('Категории и теги', {
            'fields': ('cat', 'tags')
        }),
        ('Фото и точки маршрута', {
            'fields': ('photo', 'waypoints', 'waypoints_preview'),
            'classes': ('wide',)
        }),
        ('Оптимизация', {
            'fields': ('original_route', 'original_route_link', 'is_optimized_copy'),
            'classes': ('collapse',)
        }),
        ('Системные поля', {
            'fields': ('time_create', 'time_update'),
            'classes': ('collapse',)
        }),
    )
    
    @admin.display(description="📌 Точки маршрута", boolean=True)
    def has_waypoints(self, route):
        return bool(route.waypoints and len(route.waypoints) > 0)
    
    @admin.display(description="👁️ Просмотр точек")
    def waypoints_preview(self, route):
        if not route.waypoints:
            return "❌ Нет добавленных точек"
        
        points = route.waypoints
        html = '<div style="background: #f8fafc; padding: 12px; border-radius: 8px; max-height: 300px; overflow-y: auto;">'
        html += '<table style="width: 100%; border-collapse: collapse;">'
        html += '<tr style="background: #e2e8f0;"><th style="padding: 8px;">#</th><th style="padding: 8px;">Название</th><th style="padding: 8px;">Координаты</th><th style="padding: 8px;">Остановка</th></tr>'
        
        for i, point in enumerate(points, 1):
            name = point.get('name', '-')
            lat = point.get('lat', '-')
            lon = point.get('lon', '-')
            stay = point.get('stay_time', '-')
            coords = f"{lat}, {lon}" if lat != '-' else '-'
            stay_text = f"{stay} мин" if stay != '-' else '-'
            
            html += f'<tr style="border-bottom: 1px solid #e2e8f0;">'
            html += f'<td style="padding: 8px;"><b>{i}</b></td>'
            html += f'<td style="padding: 8px;">{name}</td>'
            html += f'<td style="padding: 8px; font-family: monospace; font-size: 11px;">{coords}</td>'
            html += f'<td style="padding: 8px;">{stay_text}</td>'
            html += '</tr>'
        
        html += '</table></div>'
        return mark_safe(html)
    waypoints_preview.short_description = "👁️ Просмотр точек"
    
    @admin.display(description="🔗 Ссылка на оригинал")
    def original_route_link(self, route):
        if route.original_route:
            url = f"/admin/trips/route/{route.original_route.id}/change/"
            return mark_safe(f'<a href="{url}" target="_blank">🔗 {route.original_route.name}</a>')
        return "—"
    original_route_link.short_description = "🔗 Оригинальный маршрут"
    
    @admin.display(description="Краткое описание")
    def brief_info(self, route):
        desc_len = len(route.description) if route.description else 0
        points_count = len(route.waypoints) if route.waypoints else 0
        return f"📝 {desc_len} симв. | 📍 {points_count} точек"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('cat').prefetch_related('tags')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'routes_count')
    list_display_links = ('id', 'name')
    search_fields = ('name',)
    prepopulated_fields = {"slug": ("name",)}
    ordering = ('name',)
    
    @admin.display(description="Кол-во маршрутов")
    def routes_count(self, category):
        return category.routes.count()
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(routes_count=Count('routes'))


@admin.register(TagPost)
class TagPostAdmin(admin.ModelAdmin):
    list_display = ('id', 'tag', 'slug', 'routes_count')
    list_display_links = ('id', 'tag')
    search_fields = ('tag',)
    prepopulated_fields = {"slug": ("tag",)}
    
    @admin.display(description="Кол-во маршрутов")
    def routes_count(self, tag):
        return tag.routes.count()


@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    list_display = ('filename', 'description', 'uploaded_at', 'file_link')
    list_display_links = ('filename',)
    search_fields = ('description', 'file')
    readonly_fields = ('uploaded_at', 'file_link')
    
    @admin.display(description="Имя файла")
    def filename(self, obj):
        return obj.file.name.split('/')[-1]
    
    @admin.display(description="Ссылка")
    def file_link(self, obj):
        if obj.file:
            return mark_safe(f'<a href="{obj.file.url}" target="_blank">📎 Скачать</a>')
        return "—"