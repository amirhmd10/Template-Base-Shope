from django.views.generic import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from accounts.models import UserType


class DashboardHomeView(LoginRequiredMixin, View):

    USER_ROUTES = {
        UserType.customer.value: 'dashboard:customer:home',
        UserType.admin.value: 'dashboard:admin:home',
        # UserType.seller.value: 'dashboard:seller:home', اگر نقش جدید خواستید اضافه کنید
    }

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')

        route = self.USER_ROUTES.get(request.user.type)

        if route:
            return redirect(reverse_lazy(route))

        return redirect('accounts:login')