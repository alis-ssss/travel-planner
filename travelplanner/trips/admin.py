from django.contrib import admin
from django.contrib import messages
from django.db.models import Count
from .models import Route, Category, TagPost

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
    list_display = ('name', 'route_type', 'distance_km', 'difficulty', 'time_create', 'status', 'cat', 'brief_info')
    list_display_links = ('name',)
    list_editable = ('status',)
    list_filter = (MarriedFilter, 'cat', 'status', 'route_type', 'difficulty')
    search_fields = ['name', 'cat__name', 'description']
    list_per_page = 10
    actions = [set_published, set_draft]
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ['tags']
    readonly_fields = ('time_create', 'time_update')
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'route_type', 'description')
        }),
        ('Маршрут', {
            'fields': ('start_point', 'end_point', 'distance_km', 'estimated_time_min', 'difficulty')
        }),
        ('Категории и теги', {
            'fields': ('cat', 'tags')
        }),
        ('Статус и фото', {
            'fields': ('status', 'photo')
        }),
        ('Системные поля', {
            'fields': ('time_create', 'time_update'),
            'classes': ('collapse',)
        }),
    )
    
    @admin.display(description="Краткое описание")
    def brief_info(self, route: Route):
        desc_len = len(route.description) if route.description else 0
        return f"Описание: {desc_len} симв., {route.distance_km} км"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('cat').prefetch_related('tags')
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "cat":
            kwargs["initial"] = Category.objects.first()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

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