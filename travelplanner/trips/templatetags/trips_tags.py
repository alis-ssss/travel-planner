from django import template
from trips.models import Category

register = template.Library()

@register.simple_tag(name='get_cats')
def get_categories():
    return Category.objects.all()

@register.inclusion_tag('trips/list_categories.html')
def show_categories(cat_selected=None):
    cats = Category.objects.all()
    return {'cats': cats, 'cat_selected': cat_selected}