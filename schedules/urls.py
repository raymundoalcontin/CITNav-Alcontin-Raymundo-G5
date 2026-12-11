from django.urls import path
from . import views

urlpatterns = [
    path('', views.schedule_list, name='schedule_list'),

    path('create/', views.create_schedule, name='create_schedule'),

    path(
        'get-rooms/<int:building_id>/',
        views.get_rooms,
        name='get_rooms'
    ),
]