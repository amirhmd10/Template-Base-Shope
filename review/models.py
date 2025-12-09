from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Avg
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _



from shop.models import Product
from django.contrib.auth import get_user_model
User = get_user_model()


class ReviewStatusType(models.IntegerChoices):
    pending = 1 , _('Pending')
    accepted = 2 , _('Accepted')
    rejected = 3 , _('Rejected')


class ReviewModel(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    description = models.TextField(blank=True)

    status = models.IntegerField(
        choices=ReviewStatusType.choices,
        default=ReviewStatusType.pending.value,
    )

    rate = models.IntegerField(
        default=5 , validators=[MinValueValidator(0), MaxValueValidator(5)]
    )

    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} - { self.product.id}'

    def get_status(self):
        return {
            'id': self.status,
            'title': ReviewStatusType(self.status).name,
            'label': ReviewStatusType(self.status).label,
        }


@receiver(post_save,sender=ReviewModel)
def calculate_avg_review(sender,instance,created,**kwargs):
    if instance.status == ReviewStatusType.accepted.value:
        product = instance.product
        average_rating = ReviewModel.objects.filter(product=product, status=ReviewStatusType.accepted).aggregate(Avg('rate'))['rate__avg']
        product.avg_rate = round(average_rating,1)
        product.save()