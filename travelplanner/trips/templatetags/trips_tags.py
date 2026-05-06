from django import template
from trips.models import Category, TagPost

register = template.Library()

@register.inclusion_tag('trips/list_categories.html')
def show_categories(cat_selected=None):
    cats = Category.objects.all()
    return {'cats': cats, 'cat_selected': cat_selected}

@register.inclusion_tag('trips/list_tags.html')
def show_all_tags():
    return {'tags': TagPost.objects.all()}