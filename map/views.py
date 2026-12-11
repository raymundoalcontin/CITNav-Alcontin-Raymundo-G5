from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from schedules.models import Building, Schedule


def campus_map(request):
    buildings = Building.objects.filter(
        map_x__isnull=False,
        map_y__isnull=False
    ).order_by('building_name')

    return render(request, 'map/campus_map.html', {
        'buildings': buildings
    })



@login_required
def schedule_route(request, schedule_id):
    schedule = get_object_or_404(
        Schedule.objects.select_related('room__building'),
        id=schedule_id,
        user=request.user
    )

    building = schedule.room.building

    location_selected = False
    start_x = None
    start_y = None

    if request.method == 'POST':
        try:
            start_x = float(request.POST.get('start_x'))
            start_y = float(request.POST.get('start_y'))

            if not (0 <= start_x <= 100 and 0 <= start_y <= 100):
                raise ValueError

            location_selected = True

        except (TypeError, ValueError):
            messages.error(request, 'Please select a valid location.')

    return render(request, 'map/campus_map.html', {
        'selected_building': building,
        'schedule': schedule,
        'select_location': not location_selected,
        'location_selected': location_selected,
        'start_x': start_x,
        'start_y': start_y,
    })


def campus_map_guest(request):
    buildings = Building.objects.filter(
        map_x__isnull=False,
        map_y__isnull=False
    ).order_by('building_name')

    selected_building = None
    select_location = False
    location_selected = False
    start_x = None
    start_y = None

    if request.method == 'POST':
        building_id = request.POST.get('building_id')

        try:
            selected_building = Building.objects.get(
                id=building_id,
                map_x__isnull=False,
                map_y__isnull=False
            )

            start_x = float(request.POST.get('start_x'))
            start_y = float(request.POST.get('start_y'))

            if not (0 <= start_x <= 100 and 0 <= start_y <= 100):
                raise ValueError

            location_selected = True

        except (Building.DoesNotExist, ValueError, TypeError):
            messages.error(
                request,
                'Please select a valid building and starting location.'
            )

    else:
        building_id = request.GET.get('building_id')

        if building_id:
            try:
                selected_building = Building.objects.get(
                    id=building_id,
                    map_x__isnull=False,
                    map_y__isnull=False
                )
                select_location = True

            except Building.DoesNotExist:
                messages.error(request, 'Invalid building selected.')

    return render(
        request,
        'map/campus_map_guest.html',
        {
            'buildings': buildings,
            'selected_building': selected_building,
            'select_location': select_location,
            'location_selected': location_selected,
            'start_x': start_x,
            'start_y': start_y,
        }
    )
