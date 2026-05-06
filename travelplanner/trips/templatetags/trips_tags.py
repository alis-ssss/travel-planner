from django import template
from ..views import categories

register = template.Library()

@register.simple_tag(name='get_cats')
def get_categories():
    """Простой тег — возвращает список категорий"""
    return categories

@register.inclusion_tag('trips/list_categories.html')
def show_categories(cat_selected=0):
    """Включающий тег — возвращает HTML с категориями"""
    return {'cats': categories, 'cat_selected': cat_selected}