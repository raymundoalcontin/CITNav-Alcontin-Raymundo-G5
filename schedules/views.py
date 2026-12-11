
from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render

from .models import Building, Room, Schedule


@login_required
def schedule_list(request):
    day_order = [
        'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'
    ]

    schedules = Schedule.objects.filter(
        user=request.user
    ).order_by('start_time')

    grouped_schedules = []

    for day_code, day_name in Schedule.Day.choices:
        if day_code in day_order:
            day_schedules = schedules.filter(
                day_of_week=day_code
            )

            if day_schedules.exists():
                grouped_schedules.append({
                    'day': day_name,
                    'schedules': day_schedules
                })

    return render(
        request,
        'schedules/schedules_list.html',
        {
            'grouped_schedules': grouped_schedules
        }
    )


@login_required
def get_rooms(request, building_id):
    rooms = Room.objects.filter(
        building_id=building_id
    ).order_by('room_number')

    data = [
        {
            'id': room.id,
            'room_number': room.room_number
        }
        for room in rooms
    ]

    return JsonResponse(data, safe=False)


@login_required
def create_schedule(request):
    if request.method == 'POST':

        subject_names = request.POST.getlist('subject_name')
        subject_codes = request.POST.getlist('subject_code')
        room_ids = request.POST.getlist('room')
        building_ids = request.POST.getlist('building')
        days = request.POST.getlist('day_of_week')
        start_times = request.POST.getlist('start_time')
        end_times = request.POST.getlist('end_time')

        field_lists = [
            subject_names,
            subject_codes,
            room_ids,
            building_ids,
            days,
            start_times,
            end_times,
        ]

        try:
            if not subject_names or any(
                len(field) != len(subject_names)
                for field in field_lists
            ):
                raise ValueError("Please complete all schedule fields.")

            new_schedules = []

            with transaction.atomic():

                for i in range(len(subject_names)):

                    if not all([
                        subject_names[i].strip(),
                        subject_codes[i].strip(),
                        room_ids[i],
                        building_ids[i],
                        days[i],
                        start_times[i],
                        end_times[i],
                    ]):
                        raise ValueError("Please complete all fields.")

                    building = Building.objects.get(
                        id=int(building_ids[i])
                    )

                    room = Room.objects.get(
                        id=int(room_ids[i]),
                        building=building
                    )

                    start_time = datetime.strptime(
                        start_times[i].strip(), '%H:%M'
                    ).time()

                    end_time = datetime.strptime(
                        end_times[i].strip(), '%H:%M'
                    ).time()

                    if end_time <= start_time:
                        raise ValueError(
                            f"Invalid time for {subject_names[i]}. "
                            "Start time must be earlier than end time."
                        )

                    day_value = days[i].strip()

                    conflict = Schedule.objects.filter(
                        user=request.user,
                        day_of_week=day_value,
                        start_time__lt=end_time,
                        end_time__gt=start_time,
                    ).exists()

                    if conflict:
                        raise ValueError(
                            f"{subject_names[i]} conflicts with an existing schedule."
                        )

                    for other in new_schedules:
                        if (
                            other['day_of_week'] == day_value
                            and other['start_time'] < end_time
                            and other['end_time'] > start_time
                        ):
                            raise ValueError(
                                f"{subject_names[i]} conflicts with another "
                                "submitted schedule."
                            )

                    new_schedules.append({
                        'subject_name': subject_names[i].strip(),
                        'subject_code': subject_codes[i].strip(),
                        'room': room,
                        'day_of_week': day_value,
                        'start_time': start_time,
                        'end_time': end_time,
                    })

                for schedule in new_schedules:
                    Schedule.objects.create(
                        user=request.user,
                        entry_method=Schedule.EntryMethod.MANUAL,
                        **schedule,
                    )

            messages.success(
                request,
                'Your schedules have been saved!'
            )

            return redirect('create_schedule')

        except (
            ValueError,
            TypeError,
            IndexError,
            ValidationError,
            IntegrityError,
            Building.DoesNotExist,
            Room.DoesNotExist,
        ) as error:

            if isinstance(
                error,
                (Building.DoesNotExist, Room.DoesNotExist)
            ):
                messages.error(
                    request,
                    "Invalid building or room selected."
                )

            elif isinstance(error, IntegrityError):
                messages.error(
                    request,
                    "Unable to save schedule due to a duplicate or conflicting record."
                )

            else:
                messages.error(request, str(error))

    schedules = Schedule.objects.filter(
        user=request.user
    ).order_by('day_of_week', 'start_time')

    buildings = Building.objects.all().order_by('building_name')

    return render(
        request,
        'schedules/create_schedule.html',
        {
            'schedules': schedules,
            'buildings': buildings,
        },
    )
