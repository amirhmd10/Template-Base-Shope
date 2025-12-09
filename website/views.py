from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import TemplateView, CreateView

from website.forms import ContactForm, NewsLetterForm


class IndexView(TemplateView):
    template_name = 'wensite/index.html'


class ContactView(TemplateView):
    template_name = "website/contact.html"


class AboutView(TemplateView):
    template_name = "website/about.html"




class SendContactView(CreateView):
    """
    a class based view to show index page
    """
    http_method_names = ['post']
    form_class = ContactForm

    def form_valid(self, form):
        form.save()
        messages.success(
            self.request, 'ticket send We will contact you soon!'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request, 'Problem with your ticket!, Check your email and try again later!'
        )
        return redirect(self.request.META.get('HTTP_REFERER'))

    def get_success_url(self):
        return redirect(self.request.META.get('HTTP_REFERER'))



class NewsletterView(CreateView):
    http_method_names = ['post']
    form_class = NewsLetterForm
    success_url = '/'

    def form_valid(self, form):
        messages.success(
            self.request, 'News Will send you . Thank For your Register'
        )
        return super().form_valid(form)


    def form_invalid(self, form):
        messages.error(
            self.request, 'Problem with your ticket!, Check your email and try again'
        )
        return redirect('website:index')


