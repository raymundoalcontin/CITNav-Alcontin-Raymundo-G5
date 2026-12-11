
from django.urls import path
from . import views

urlpatterns = [
    path('', views.campus_map, name='campus_map'),

    path(
        'route/<int:schedule_id>/',
        views.schedule_route,
        name='schedule_route'
    ),

    path(
        'guest/',
        views.campus_map_guest,
        name='campus_map_guest'
    ),
]
