from django.contrib.auth.base_user import BaseUserManager, AbstractBaseUser
from django.contrib.auth.models import AbstractUser, PermissionsMixin
from django.core.validators import RegexValidator
from django.db.models.signals import post_save
from django.utils.translation import gettext_lazy as _
from .validators import validate_iranian_cellphone_number
from django.db import models

class UserType(models.IntegerChoices):
    customer= 1 , _('Customer')
    admin= 2 , _('Admin')
    superuser= 3 , _('Supervisor')



class UserManager(BaseUserManager):

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('The given email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)


    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

    #   Here we set the priority to user

        extra_fields.setdefault('type', UserType.superuser)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        return self._create_user(email, password, **extra_fields)




class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(_('email address'), unique=True)
    phone = models.CharField(
        _('phone number'),
        max_length=15,
        validators=[validate_iranian_cellphone_number]
    )
    is_staff = models.BooleanField(_('staff status'), default=False)
    is_superuser = models.BooleanField(_('superuser status'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    is_verified = models.BooleanField(_('verified'), default=False)
    type = models.IntegerField(choices=UserType.choices,default=UserType.admin,)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    first_name = models.CharField(_('first name'), max_length=50)
    last_name = models.CharField(_('last name'), max_length=50)

    # two_factory_enabled = models.BooleanField(_('two-factory enabled'), default=False)



    objects = UserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['phone']


    def __str__(self):
        return self.email







class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE , related_name='profile')

    # phone= models.CharField(_('phone number'),validators=[validate_iranian_cellphone_number], max_length=20)
    image = models.ImageField(_('image'),upload_to='profile/', null=True, blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    national_code = models.CharField(_('national code'), max_length=10)
    birthday = models.DateField(_('birthday'), null=True, blank=True)
    bio = models.TextField(_('bio'), null=True, blank=True)

    # email_code = models.CharField(_('email code'), max_length=6,blank=True,null=True)
    # sms_code = models.CharField(_('sms code'), max_length=6,blank=True,null=True)



    def get_fullname(self):
        name_parts = [self.first_name, self.last_name]
        full_name = " ".join(part for part in name_parts if part)
        return full_name if full_name else "New User"


    def get_short_name(self):
        return self.first_name



class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    title = models.CharField(_('title'), max_length=50)
    receiver_name = models.CharField(_('receiver name'), max_length=100)
    receiver_phone = models.CharField(
        _('receiver phone'),
        max_length=11,
        validators=[RegexValidator(r'^09\d{9}$', _('Invalid phone number'))]
    )
    province = models.CharField(_('province'), max_length=50)
    city = models.CharField(_('city'), max_length=50)
    address = models.TextField(_('address'))
    postal_code = models.CharField(
        _('postal code'),
        max_length=10,
        validators=[RegexValidator(r'^\d{10}$', _('Postal code must be 10 digits'))]
    )
    is_default = models.BooleanField(_('is default'), default=False)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Address')
        verbose_name_plural = _('Addresses')
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.email}"


