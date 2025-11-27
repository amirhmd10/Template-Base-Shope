import re
from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.db.transaction import commit
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from accounts.admin import User
from accounts.models import Profile, Address



# ------------------------------------------------
# ------------------------------------------------

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label=_("Email"),
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label=_('Password'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'password',
            'autocomplete':'current-password'
        })
    )
    error_messages = {
        'invalid_login': _('Please enter a correct Email Or Password '),
        'inactive': _('This account is inactive.'),
    }

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_active:
            raise ValidationError(
                _('Please check your email and confirm your email to activate your account.')
                ,code='Email Not Verified'
            )

        if user.is_blocked :
            raise ValidationError(
                _('This account is blocked.'),
                code='Blocked'
            )

        if not user.is_verified :
            raise ValidationError(
                _('This account is not verified.')
                , code='Not_Verified'
            )


# ------------------------------------------------
# ------------------------------------------------

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(
        label=_('Email'),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email',
            "autocomplete":"email"
        })
    )

    phone = forms.CharField(
        label=_('Phone'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'phone',
            'dir':'ltr'
        })
    )

    first_name = forms.CharField(
        label=_('First Name'),
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'first name',
        })
    )

    last_name = forms.CharField(
        label=_('Last Name'),
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'last name',
        })
    )


    password1 = forms.CharField(
        label=_('Password'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'password must at least 8 characters long',
            'autocomplete':'new-password'
        })
    )


    password2 = forms.CharField(
        label=_('Password confirmation'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'password must at least 8 characters long',
            'autocomplete':'new-password'
        })
    )

    # terms_accepted = forms.BooleanField(
    #     label=_('Terms accepted'),
    #     widget=forms.CheckboxInput(attrs={
    #         'class': 'form-check-input',
    #     }),
    #     error_messages={'required': _('This field is required.')}
    # )
    #
    # newsletter = forms.BooleanField(
    #     label=_('Newsletter'),
    #     widget=forms.CheckboxInput(attrs={
    #         'class': 'form-check-input',
    #     })
    # )
    #
    #
    #

    class Meta:
        model = User
        fields = ('email', 'phone', 'first_name', 'last_name', 'password1', 'password2')


    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already in use.')
        return email


    def clean_phone(self):
        phone = self.cleaned_data.get('phone')

        if not re.match(r'^09\d{9}$', phone):
            raise ValidationError('Invalid phone number.')
        if User.objects.filter(phone=phone).exists():
            raise ValidationError('This phone number is already in use.')
        return phone


    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')

        if password1 and len(password1) < 8:
            raise ValidationError('Password must be at least 8 characters long.')

        if password1 != password2 :
            raise ValidationError('Passwords do not match.')
        return password2



# ------------------------------------------------
# ------------------------------------------------


class ProfileUpdateForm(forms.ModelForm):
    birth_data = forms.DateField(
        required=False,
        label=_('Birth date'),
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'placeholder': 'YYYY-MM-DD',
            'type': 'date',
            'max': timezone.now().date().isoformat()
        })
    )

    national_code = forms.CharField(
        required=False,
        label=_('National code'),
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'National code',
            'dir':'ltr'
        })
    )

    avatar = forms.ImageField(
        required=False,
        label=_('Avatar'),
        widget=forms.FileInput(attrs={
            'class': 'form-control',
        })
    )

    class Meta:
        model = Profile
        fields = ('birth_data', 'national_code', 'avatar' , 'bio')


    def clean_national_code(self):
        national_code = self.cleaned_data.get('national_code')
        if national_code and not re.match(r'^\d{10}$', national_code):
            raise ValidationError('Invalid national code.Must be 10 digits.')
        return national_code



# ------------------------------------------------
# ------------------------------------------------

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(
        disabled=True,
        label=_('Email'),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
        })
    )

    phone = forms.CharField(
        label=_('Phone'),
        disabled=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
        })
    )

    class Meta:
        model = User
        fields = ('email', 'phone' , 'first_name', 'last_name')
        widgets={
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }


# ------------------------------------------------
# ------------------------------------------------


class AddressForm(forms.ModelForm):
    is_default = forms.BooleanField(
        label='آدرس پیش‌فرض',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    class Meta:
        model = Address
        fields = ['title', 'receiver_name', 'receiver_phone', 'province',
                 'city', 'address', 'postal_code', 'is_default']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'مثال: منزل، محل کار'
            }),
            'receiver_name': forms.TextInput(attrs={'class': 'form-control'}),
            'receiver_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'dir': 'ltr',
                'placeholder': '۰۹۱۲۳۴۵۶۷۸۹'
            }),
            'province': forms.Select(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'آدرس کامل شامل خیابان، کوچه، پلاک، واحد'
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control',
                'dir': 'ltr',
                'placeholder': '۱۲۳۴۵۶۷۸۹۰'
            }),
        }

    def clean_receiver_phone(self):
        phone = self.cleaned_data.get('receiver_phone')
        if phone and not re.match(r'^09\d{9}$', phone):
            raise ValidationError('شماره موبایل معتبر نیست')
        return phone

    def clean_postal_code(self):
        postal_code = self.cleaned_data.get('postal_code')
        if postal_code and not re.match(r'^\d{10}$', postal_code):
            raise ValidationError('کد پستی باید ۱۰ رقم باشد')
        return postal_code


# ------------------------------------------------
# ------------------------------------------------

class PasswordChangeForm(forms.Form):
    old_password = forms.CharField(
        label=_('Old password'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'current-password',
        })
    )
    new_password1 = forms.CharField(
        label=_('New password'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
        }),
        help_text=password_validation.password_validators_help_text_html(),
    )
    new_password2 = forms.CharField(
        label=_('New password confirmation'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
        })
    )

    def __init__(self,user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        old_password = self.cleaned_data.get('old_password')
        if old_password and not self.user.check_password(old_password):
            raise ValidationError('Invalid old password.')
        return old_password

    def clean_new_password1(self):
        password1 = self.cleaned_data.get('new_password1')
        password2 = self.cleaned_data.get('new_password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('passwords do not match.')
        password_validation.validate_password(password2 , self.user)
        return password1

    def save(self, commit=True):
        password = self.cleaned_data.get('new_password1')
        self.user.set_password(password)
        if commit:
            self.user.save()
        return self.user



# ------------------------------------------------
# ------------------------------------------------

class EmailVerificationForm(forms.Form):
    email = forms.EmailField(
        label=_('Email'),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@gmail.com',
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not User.objects.filter(email=email).exists():
            raise ValidationError('User with this email does not exist.')
        return email


# ------------------------------------------------
# ------------------------------------------------

class PhoneVerificationForm(forms.Form):
    phone = forms.CharField(
        label=_('Phone'),
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'phone',
        })
    )
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\d{9}$', phone):
            raise ValidationError('User with this phone number does not exist.')
        return phone


# ------------------------------------------------
# ------------------------------------------------

class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(
        label=_('Email'),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'autocomplete': 'email',
        })
    )
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not User.objects.filter(email=email).exists():
            raise ValidationError('User with this email does not exist.')
        return email


        # If Validate With email or Phone For validate Data


        # data = self.cleaned_data.get('email_or_phone')
        # if '@' in data:
        #     # ایمیل
        #     if not User.objects.filter(email=data).exists():
        #         raise ValidationError('کاربری با این ایمیل وجود ندارد')
        # else:
        #     # شماره موبایل
        #     if not re.match(r'^09\d{9}$', data):
        #         raise ValidationError('شماره موبایل معتبر نیست')
        #     if not User.objects.filter(phone=data).exists():
        #         raise ValidationError('کاربری با این شماره موبایل وجود ندارد')
        # return data

# ------------------------------------------------
# ------------------------------------------------


class ResetPasswordForm(forms.Form):
    new_password1 = forms.CharField(
        label=_('New password'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
        })
    )
    new_password2 = forms.CharField(
        label=_('New password confirmation'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
        })
    )

    def __init__(self,user,*args,**kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_new_password2(self):
        password1 = self.cleaned_data.get('new_password1')
        password2 = self.cleaned_data.get('new_password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('passwords do not match.')
        password_validation.validate_password(password2 , self.user)
        return password2

    def save(self):
        password = self.cleaned_data.get('new_password1')
        self.user.set_password(password)
        if commit:
            self.user.save()
        return self.user

# ------------------------------------------------
# ------------------------------------------------

class TwoFactorVerificationForm(forms.Form):
    code = forms.CharField(
        label=_('Code'),
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '000000',
            'dir': 'ltr',
            'style': 'letter-spacing: 5px; font-size: 18px;'
        })
    )

    def clean_code(self):
        code = self.cleaned_data.get('code')
        if not code.isdigit()or len(code) != 6:
            raise ValidationError('code must be 6 digits.')
        return code





