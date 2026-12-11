
from django.contrib.auth.mixins import (
    LoginRequiredMixin, UserPassesTestMixin
)
from django.views.generic import TemplateView
from accounts.models import CustomUser
from schedules.models import Schedule


def dashboard(request):
    schedule_count = Schedule.objects.filter(
        user=request.user
    ).count()

    context = {
        'schedule_count': schedule_count,
        # Keep your other existing context variables here
    }

    return render(request, 'dashboard/home.html', context)


class AdminPanelView(LoginRequiredMixin,
                     UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_panel.html"

    def test_func(self):
        user = self.request.user

        return (
            user.is_superuser or
            user.role == CustomUser.Role.ADMIN
        )


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["schedule_count"] = Schedule.objects.filter(
        user=user
    ).count()

        context["member_count"] = CustomUser.objects.count()
        context["is_admin"] = (
            user.is_superuser or
            user.role == CustomUser.Role.ADMIN
        )

        return context
