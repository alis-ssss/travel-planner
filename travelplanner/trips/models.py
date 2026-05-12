from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.conf import settings

class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Route.Status.PUBLISHED)

class Category(models.Model):
    name = models.CharField(max_length=100, db_index=True, verbose_name="Название категории")
    slug = models.SlugField(max_length=255, unique=True, db_index=True, verbose_name="URL")
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('category', kwargs={'cat_slug': self.slug})
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

class TagPost(models.Model):
    tag = models.CharField(max_length=100, db_index=True, verbose_name="Тег")
    slug = models.SlugField(max_length=255, unique=True, db_index=True, verbose_name="URL")
    
    def __str__(self):
        return self.tag
    
    def get_absolute_url(self):
        return reverse('tag', kwargs={'tag_slug': self.slug})
    
    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"

class Route(models.Model):
    class Status(models.IntegerChoices):
        DRAFT = 0, 'Черновик'
        PUBLISHED = 1, 'Опубликовано'
    
    class RouteType(models.TextChoices):
        MOUNTAIN = 'mountain', 'Горный'
        COASTAL = 'coastal', 'Прибрежный'
        URBAN = 'urban', 'Городской'
        FOREST = 'forest', 'Лесной'
        WATER = 'water', 'Водный'
    
    name = models.CharField(max_length=200, verbose_name="Название маршрута")
    slug = models.SlugField(max_length=200, unique=True, db_index=True, verbose_name="URL")
    route_type = models.CharField(max_length=20, choices=RouteType.choices, default=RouteType.URBAN, verbose_name="Тип маршрута")
    start_point = models.CharField(max_length=200, verbose_name="Начало")
    end_point = models.CharField(max_length=200, verbose_name="Конец")
    distance_km = models.FloatField(verbose_name="Расстояние (км)", default=0)
    estimated_time_min = models.IntegerField(verbose_name="Время (мин)", default=0)
    difficulty = models.IntegerField(verbose_name="Сложность (1-5)", default=1)
    description = models.TextField(blank=True, verbose_name="Описание")
    photo = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True, null=True, verbose_name="Фото")
    time_create = models.DateTimeField(auto_now_add=True, verbose_name="Время создания")
    time_update = models.DateTimeField(auto_now=True, verbose_name="Время обновления")
    status = models.IntegerField(choices=Status.choices, default=Status.DRAFT, verbose_name="Статус")
    
    cat = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='routes', verbose_name="Категория")
    tags = models.ManyToManyField(TagPost, related_name='routes', blank=True, verbose_name="Теги")
    
    objects = models.Manager()
    published = PublishedManager()

    waypoints = models.JSONField(default=list, blank=True, verbose_name="Точки маршрута")
    original_route = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name="Исходный маршрут"
    )
    is_optimized_copy = models.BooleanField(default=False, verbose_name="Оптимизированная копия")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Автор",
        related_name='routes'
    )
    
    def get_optimized_waypoints(self):
        if not self.waypoints:
            return []
        optimized = [wp for wp in self.waypoints if wp.get('keep', True)]
        if len(optimized) < len(self.waypoints):
            for wp in optimized:
                wp['optimized'] = True
        return optimized
    
    def get_total_distance_km(self):
        if not self.waypoints or len(self.waypoints) < 2:
            return self.distance_km
        return sum([wp.get('distance_to_next', 0) for wp in self.waypoints[:-1]])

    class Meta:
        ordering = ['-time_create']
        indexes = [
            models.Index(fields=['-time_create']),
            models.Index(fields=['slug']),
        ]
        verbose_name = "Маршрут"
        verbose_name_plural = "Маршруты"
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('route_detail', kwargs={'route_slug': self.slug})
    
class UploadedFile(models.Model):
    file = models.FileField(upload_to='uploads/%Y/%m/%d/', verbose_name="Файл")
    description = models.CharField(max_length=255, blank=True, verbose_name="Описание")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")
    
    class Meta:
        verbose_name = "Загруженный файл"
        verbose_name_plural = "Загруженные файлы"
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.file.name
    
    def filename(self):
        return self.file.name.split('/')[-1]