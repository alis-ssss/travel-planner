from django import forms
from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.core.exceptions import ValidationError
from .models import Route, Category, TagPost

class AddRouteForm(forms.ModelForm):
    
    cat = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        empty_label="Категория не выбрана",
        label="Категория"
    )
    tags = forms.ModelMultipleChoiceField(
        queryset=TagPost.objects.all(),
        required=False,
        label="Теги",
        widget=forms.SelectMultiple(attrs={'class': 'form-multiple'})
    )
    waypoints_json = forms.CharField(
        required=False,
        label="Точки маршрута (JSON)",
        widget=forms.Textarea(attrs={
            'class': 'form-textarea',
            'placeholder': '''[
  {"order": 1, "name": "Москва", "lat": 55.751244, "lon": 37.618423, "description": "Столица", "stay_time": 120},
  {"order": 2, "name": "Сергиев Посад", "lat": 56.315278, "lon": 38.134722, "description": "Троице-Сергиева Лавра", "stay_time": 180}
]'''
        })
    )

    class Meta:
        model = Route
        fields = ['name', 'slug', 'route_type', 'start_point', 'end_point', 
                  'distance_km', 'estimated_time_min', 'difficulty', 
                  'description', 'photo', 'status', 'cat', 'tags']
        labels = {
            'name': 'Название маршрута',
            'slug': 'URL',
            'route_type': 'Тип маршрута',
            'start_point': 'Начальная точка',
            'end_point': 'Конечная точка',
            'distance_km': 'Расстояние (км)',
            'estimated_time_min': 'Время в пути (мин)',
            'difficulty': 'Сложность (1-5)',
            'description': 'Описание',
            'photo': 'Фотография',
            'status': 'Статус',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Например: Кольцо Байкала'}),
            'slug': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'naimer: baikal-ring'}),
            'route_type': forms.Select(attrs={'class': 'form-select'}),
            'start_point': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Откуда начинается маршрут'}),
            'end_point': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Где заканчивается маршрут'}),
            'distance_km': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1'}),
            'estimated_time_min': forms.NumberInput(attrs={'class': 'form-input'}),
            'difficulty': forms.NumberInput(attrs={'class': 'form-input', 'min': '1', 'max': '5'}),
            'description': forms.Textarea(attrs={'cols': 50, 'rows': 10, 'class': 'form-textarea'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def save(self, commit=True):
        route = super().save(commit=False)
        if self.cleaned_data.get('waypoints_json'):
            try:
                import json
                route.waypoints = json.loads(self.cleaned_data['waypoints_json'])
            except json.JSONDecodeError:
                route.waypoints = []
        if commit:
            route.save()
            self.save_m2m()
        return route
    
    def clean_name(self):
        name = self.cleaned_data['name']
        if len(name) < 5:
            raise ValidationError('Название маршрута должно содержать минимум 5 символов')
        if len(name) > 100:
            raise ValidationError('Название маршрута не должно превышать 100 символов')
        return name
    
    def clean_slug(self):
        slug = self.cleaned_data['slug']
        if Route.objects.filter(slug=slug).exists():
            raise ValidationError('Маршрут с таким URL уже существует')
        return slug
    
    def clean_distance_km(self):
        distance = self.cleaned_data['distance_km']
        if distance <= 0:
            raise ValidationError('Расстояние должно быть положительным числом')
        if distance > 10000:
            raise ValidationError('Маршрут не может быть длиннее 10000 км')
        return distance
    
    def clean_estimated_time_min(self):
        time_min = self.cleaned_data['estimated_time_min']
        if time_min <= 0:
            raise ValidationError('Время должно быть положительным числом')
        return time_min
    
    def clean(self):
        cleaned_data = super().clean()
        distance = cleaned_data.get('distance_km')
        time_min = cleaned_data.get('estimated_time_min')
        
        if distance and time_min:
            avg_speed = distance / (time_min / 60)
            if avg_speed < 5:
                raise ValidationError('Слишком низкая средняя скорость. Проверьте данные.')
            if avg_speed > 120:
                raise ValidationError('Слишком высокая средняя скорость. Проверьте данные.')
        
        return cleaned_data


class UploadFileForm(forms.Form):
    file = forms.FileField(
        label="Выберите файл",
        help_text="Можно загрузить изображение или документ",
        widget=forms.FileInput(attrs={'class': 'form-file'})
    )
    description = forms.CharField(
        max_length=255,
        required=False,
        label="Описание файла",
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Необязательное описание'})
    )


class SearchForm(forms.Form):
    query = forms.CharField(
        max_length=100,
        required=False,
        label="Поиск",
        widget=forms.TextInput(attrs={'class': 'search-input', 'placeholder': 'Название или описание...'})
    )
    min_distance = forms.FloatField(
        required=False,
        label="Мин. расстояние (км)",
        widget=forms.NumberInput(attrs={'class': 'form-input'})
    )
    max_distance = forms.FloatField(
        required=False,
        label="Макс. расстояние (км)",
        widget=forms.NumberInput(attrs={'class': 'form-input'})
    )
    route_type = forms.ChoiceField(
        required=False,
        choices=[('', 'Все типы')] + list(Route.RouteType.choices),
        label="Тип маршрута"
    )
    min_difficulty = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=5,
        label="Мин. сложность",
        widget=forms.NumberInput(attrs={'class': 'form-input'})
    )