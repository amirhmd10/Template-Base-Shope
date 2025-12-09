from django.utils.translation import gettext_lazy as _
from django import forms
from .models import ContactModel , NewsLetter

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactModel
        fields = ["subject","full_name","email","phone_number","content"]


        error_messages={
            'email':{
                'required':"This field is required."
            },
            'subject':{
                'required':"This field is required."
            },
            'content':{
                'required':"This field is required.",
                'min_length':'length is short'
            },
            'full_name':{
                'required':"This field is required."
            }
        }
class NewsLetterForm(forms.ModelForm):
    first_name = forms.CharField(label="First Name",max_length=30)
    class Meta:
        model = NewsLetter
        fields = ["email","first_name"]

    def clean_first_name(self):
        if len(self.cleaned_data['first_name']) > 0:
            raise forms.ValidationError("Please leave this field blank.")
        return self.cleaned_data['first_name']

    def save(self, commit=True):
        newsletter, created = NewsLetter.objects.get_or_create(email=self.cleaned_data.get("email"))
        return newsletter
