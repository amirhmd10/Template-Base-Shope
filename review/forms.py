from django.forms import forms

from review.models import ReviewModel
from shop.models import Product , ProductStatus

class SubmitReviewForm(forms.ModelForm):
    class Meta:
        model = ReviewModel
        error_messages = {
            'description':{
                'required':"This field is required."
            }
        }

    def clean(self):
        clean_data = super().clean()
        product = clean_data.get('product')

        try :
            Product.objects.get(id=product.id , status = ProductStatus.published.value)
        except Product.DoesNotExist:
            raise forms.ValidationError("This product does not exist")

        return clean_data


