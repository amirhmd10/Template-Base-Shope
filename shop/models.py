
from django.db import models
from django.template.defaultfilters import slugify
from django.utils.translation import gettext_lazy as _

from django.core.validators import MinValueValidator , MaxValueValidator
from decimal import Decimal

from django.contrib.auth import get_user_model

User = get_user_model()

# --------------------------------------------------------


class ProductStatus(models.IntegerChoices):
    published = 1 , _('Show')
    draft = 2 , _('Draft')

# --------------------------------------------------------

class ProductCategory(models.Model):
    title = models.CharField(_('Product title'), max_length=100)
    slug = models.SlugField(_('Product slug'), unique=True , allow_unicode=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Product category')
        ordering = ['-created_at']


    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title , allow_unicode=True)
        super().save(*args, **kwargs)


# --------------------------------------------------------


class Product(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT ,)
    category = models.ManyToManyField(ProductCategory , related_name='products')

    title = models.CharField(_('Product title'), max_length=100)
    slug = models.SlugField(_('Product slug'), unique=True , allow_unicode=True , db_index=True)
    image= models.ImageField(
        _('Product image'), null=True, blank=True ,
        upload_to='products/images' ,default='products/default.jpg')
    description = models.TextField(_('Product description'))
    brief_description = models.TextField(_('Product brief description') , null=True, blank=True)
    stock = models.PositiveIntegerField(_('Product stock'), default=0)
    status = models.IntegerField(_('Product statuses'), choices=ProductStatus.choices, default=ProductStatus.published)


    price = models.DecimalField(
        _('Product price'), max_digits=15,
        decimal_places=0 , validators=[MinValueValidator('0')])


    discount = models.PositiveIntegerField(
        _('Discount (%)'),default=0 ,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    avg_rate = models.DecimalField(
        _('Average rate'),
        max_digits=3,
        decimal_places=2,
        default=Decimal('0.00')
    )


    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Product')
        ordering = ['-created_at']

    def __str__(self):
        return self.title


    def save (self, *args, **kwargs ):
        if not self.slug:
            self.slug = slugify(self.title , allow_unicode=True)

        super().save(*args, **kwargs)

    def is_discount(self):
        return self.discount > 0

    #calculate price if have discount

    def final_price(self):
        if not self.is_discount():
            return self.price

        discount_amount = (self.price * Decimal(self.discount)) / Decimal('100')
        final_amount = self.price - discount_amount

        return final_amount.quantize(Decimal('1'))

    # show this as pay price in site
    def final_price_toman (self):
        return int(self.final_price() / 10)

    # the main price of product without calculate discount

    def price_toman(self):
        return int (self.price / 10)


    def is_published(self):
        return self.status == ProductStatus.published.value


# --------------------------------------------------------


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE , related_name='gallery')
    file = models.ImageField(_('Product image'), upload_to='products/extra-images')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Product image')
        ordering = ['-created_at']


# --------------------------------------------------------

class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT )
    product = models.ForeignKey(Product, on_delete=models.CASCADE , related_name='wishlists')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Wishlist')
        ordering = ['-created_at']
        unique_together = ('user', 'product')

    def __str__(self):
        return self.product.title



