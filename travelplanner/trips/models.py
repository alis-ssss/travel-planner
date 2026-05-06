from django.db import models
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    slug = models.SlugField(max_length=100, unique=True, db_index=True, verbose_name="URL")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

class Route(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название маршрута")
    slug = models.SlugField(max_length=100, unique=True, db_index=True, verbose_name="URL")
    start_point = models.CharField(max_length=200, verbose_name="Начало")
    end_point = models.CharField(max_length=200, verbose_name="Конец")
    distance_km = models.FloatField(verbose_name="Расстояние (км)", default=0)
    estimated_time_min = models.IntegerField(verbose_name="Время (мин)", default=0)
    description = models.TextField(blank=True, verbose_name="Описание")
    is_optimized = models.BooleanField(default=False, verbose_name="Оптимизирован")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, null=True, verbose_name="Категория")
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('route_detail', args=[str(self.id)])
    
    class Meta:
        verbose_name = "Маршрут"
        verbose_name_plural = "Маршруты"