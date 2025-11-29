import random
import string

from django.conf import settings
from django.contrib.auth.views import PasswordChangeView
from django.core.mail import send_mail
from django.urls import reverse_lazy


from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _


from django.views.generic import FormView, CreateView, UpdateView, DeleteView
from django.views import View


from django.shortcuts import render, redirect, get_object_or_404

# WE CREATE THIS

from .utils.email_services import send_verification_email
from .utils.sms_services import send_verification_sms
from .models import Profile, Address
from .forms import (
    CustomAuthenticationForm, UserRegisterForm, ProfileUpdateForm,
    UserUpdateForm, AddressForm, PasswordChangeForm, EmailVerificationForm,
    PhoneVerificationForm, ForgotPasswordForm, ResetPasswordForm,
    TwoFactorVerificationForm
)

#CONTRIB.AUTH
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login , logout , authenticate
from django.contrib.auth import get_user_model
User = get_user_model()



class RegisterView(View):

    def get(self,request):
        form = UserRegisterForm()
        return render  (request,'accounts/register.html', {'form':form})

    def post(self, request):
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()


            # Create profile for the user
            Profile.objects.create(
                user=user,
                first_name=user.first_name,
                last_name=user.last_name
            )

            verification_code = send_verification_email(user.email)

            # ذخیره در سشن
            request.session['email_verification_code'] = verification_code
            request.session['email_verification_user_id'] = user.id

            request.session.set_expiry(300)


            messages.success(
                request,
                _('Registration successful! Please check your email to verify your account.'))

            return redirect('accounts:login')

        return render(request, 'accounts/register.html', {'form': form})


class CustomLoginView(View):
    def get(self,request):
        form = CustomAuthenticationForm()
        return render (request , 'accounts/login.html' , {'form':form})

    def post(self,request):
        form = CustomAuthenticationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email_code')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email , password=password)

            if user is not None:

                # if user.two_factory_enabled:
                #     request.session['pending_user_id'] = user.id
                #     return redirect('accounts:two_factory_verify')
                #

                login(request, user)
                messages.success(request, _('Login successful!'))
                return redirect ('accounts:home')

        return render (request ,'accounts/login.html' , {'form': form} )


class LogoutView(View):
    def get(self,request):
        logout(request)
        messages.success(request, _('Logout successful!'))
        return redirect('accounts:home')




@method_decorator(login_required , name='dispatch')
class ProfileView(View):
    def get(self,request):
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)

        return render (request , 'accounts/profile.html' , {
            'user_form': user_form ,
            'profile_form': profile_form ,
        })

    def post(self,request):
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user.profile
        )

        if user_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, _('Profile updated successfully!'))
            return redirect('accounts:profile')

        return render(request, 'accounts/profile.html', {
            'user_form': user_form,
            'profile_form': profile_form
        })


@method_decorator(login_required , name='dispatch')
class AddressListView(View):
    def get(self,request):
        model= Address
        template = 'accounts/address_list.html'
        context_object_name = 'addresses'

        def get_queryset(self):
            return Address.objects.filter(user=self.request.user)


@method_decorator(login_required, name='dispatch')
class AddressCreateView(CreateView):
    model = Address
    form_class = AddressForm
    template_name = 'accounts/address_form.html'
    success_url = reverse_lazy('accounts:address_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, _('Address added successfully!'))
        return super().form_valid(form)

@method_decorator(login_required, name='dispatch')
class AddressUpdateView(UpdateView):
    model = Address
    form_class = AddressForm
    template_name = 'accounts/address_form.html'
    success_url = reverse_lazy('accounts:address_list')

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, _('Address updated successfully!'))
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class AddressDeleteView(DeleteView):
    model = Address
    template_name = 'accounts/address_confirm_delete.html'
    success_url = reverse_lazy('accounts:address_list')

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, _('Address deleted successfully!'))
        return super().delete(request, *args, **kwargs)



@method_decorator(login_required, name='dispatch')
class PasswordChangeView(View):
    def get(self,request):
        form = PasswordChangeForm(user=request.user)
        return render(request, 'accounts/password_change.html', {'form': form})

    def post(self,request):
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Password changed successfully!'))
            return redirect('accounts:password_change')

        return render(request, 'accounts/password_change.html', {'form': form})


class ForgotPasswordView(View):
    def get(self,request):
        form = ForgotPasswordForm()
        return render(request , 'accounts/forget_password.html' , {'form':form})


    def post(self,request):
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email_code')
            reset_token = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
            request.session['reset_token'] = reset_token
            request.session['reset_email'] = email

            reset_url = request.build_absoulute_url(
                f'/accounts/reset_password/{reset_token}',
            )

            send_mail(
                _('Password reset'),
                f'Password reset: {reset_url}',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )

            messages.success(
                request,
                _('Password reset email sent successfully!'),
            )
            return redirect('accounts:home')
        return render (request , 'accounts/forget_password.html', {'form': form})



class ResetPasswordView(View):
    def get(self,request , token):
        if request.session.get('reset_token') != token:
            messages.error(request, _('Invalid Or Expired Token!'))
            return redirect('accounts:forgot_password')

        form = ResetPasswordForm(user = None)
        return render (request , 'accounts/reset_password.html' , {'form': form})


    def post(self,request , token):

        if request.session.get('reset_token') != token:
            messages.error(request, _('Invalid Or Expired Token!'))
            return redirect('accounts:forgot_password')

        email = request.session.get('email_code')
        user = get_object_or_404(User, email=email)

        form = ResetPasswordForm(user, data = request.POST)
        if form.is_valid():
            form.save()

            del request.session['reset_token']
            del request.session['reset_email']
            messages.success(
                request,
                _('Password reset email sent successfully!'),
            )
            return redirect('accounts:login')

        return render (request , 'accounts/email_verification.html', {'form': form})





class EmailVerificationView(View):
    def get(self,request):
        form = EmailVerificationForm()
        return render(request, 'accounts/phone_verification.html', {'form': form})

    def post(self,request):
        form = EmailVerificationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email_code')

            messages.success(
                request,
                _('Email verification email sent successfully!'),
            )
            return redirect('accounts:home')

        return render(request , 'accounts/email_verification.html', {'form': form})





class PhoneVerificationView(View):
    def get(self,request):
        form = PhoneVerificationForm()
        return render(request , 'accounts/phone_verification.html', {'form': form})

    def post(self,request):
        form = PhoneVerificationForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data.get('phone')

            verification_code = ''.join(random.choices(string.digits, k=6))
            request.session['verification_code'] = verification_code
            request.session['verification_phone'] = phone

            messages.success(
                request,
                _('Verification code sent to your phone!')
            )
            return redirect('accounts:verify_code')

        return render(request, 'accounts/phone_verification.html', {'form': form})



class TwoFactorVerificationView(View):
    def get(self,request):
        if 'pendding_user_id' not in request.session:
            return redirect('accounts:login')

        form = TwoFactorVerificationForm()
        return render( request ,'accounts/two_factor_verify.html', {'form': form} )


    def post(self,request):
        if 'pending_user_id' not in request.session:
            return redirect('accounts:login')

        form = TwoFactorVerificationForm(request.POST)
        if form.is_valid():


            # In a real application, you would verify against stored code

            user_id = request.session['pending_user_id']
            user = get_object_or_404(User, id=user_id)
            login(request, user)
            del request.session['pending_user_id']


            messages.success(
                request,
                _('Two-factor verification email sent successfully!'),
            )

            return redirect('accounts:home')
        return render (request ,'accounts/two_factor_verify.html', {'form': form} )




@method_decorator(login_required, name='dispatch')
class SetDefaultAddressView(View):
    def post(self, request, pk):
        address = get_object_or_404(Address, pk=pk, user=request.user)

        # Set all addresses to non-default first
        Address.objects.filter(user=request.user).update(is_default=False)

        # Set the selected address as default
        address.is_default = True
        address.save()

        messages.success(request, _('Default address updated successfully!'))
        return redirect('accounts:address_list')


    # use massages in Html use This Format

#     { % if messages %}
#     < div
#
#     class ="messages" >
#
#     { %
#     for message in messages %}
#     < div
#
#     class ="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert" >
#
#     < div
#
#     class ="d-flex align-items-center" >
#
#     { % if message.tags == 'success' %}
#     < i
#
#     class ="bi bi-check-circle-fill me-2" > < / i >
#
#
# { % elif message.tags == 'error' or message.tags == 'danger' %}
# < i
#
#
# class ="bi bi-exclamation-triangle-fill me-2" > < / i >
#
#
# { % elif message.tags == 'warning' %}
# < i
#
#
# class ="bi bi-exclamation-circle-fill me-2" > < / i >
#
#
# { % elif message.tags == 'info' %}
# < i
#
#
# class ="bi bi-info-circle-fill me-2" > < / i >
#
#
# { % endif %}
# < span > {{message}} < / span >
# < / div >
# < button
# type = "button"
#
#
# class ="btn-close" data-bs-dismiss="alert" > < / button >
#
# < / div >
# { % endfor %}
# < / div >
# { % endif %}
