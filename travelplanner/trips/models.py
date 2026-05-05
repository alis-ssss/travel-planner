from django.db import models

class Route(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название маршрута")
    start_point = models.CharField(max_length=200, verbose_name="Начало")
    end_point = models.CharField(max_length=200, verbose_name="Конец")
    distance_km = models.FloatField(verbose_name="Расстояние (км)", default=0)
    estimated_time_min = models.IntegerField(verbose_name="Время (мин)", default=0)
    
    def __str__(self):
        return self.name