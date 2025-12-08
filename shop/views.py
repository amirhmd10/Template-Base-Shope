from msilib.schema import ListView

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import render
from django.core.exceptions import FieldError
from django.views import View
from django.views.generic import DetailView

from .product_filters import ProductFilter

from .models import Product, ProductStatus, Wishlist , ProductCategory
from review.models import ReviewModel,ReviewStatusType



class ShopProductGridView(ListView):
    template_name = 'shop/product-grid.html'
    paginate_by = 9


    def get_paginate_by(self, queryset):
        return self.request.GET.get('page_size', self.paginate_by)

    def get_queryset(self):
        return ProductFilter(self.request).apply()



    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()

        context['is_whished'] =Wishlist.objects.filter(
            user=self.request.user,
        ).values_list('product_id', flat=True)if self.request.user.is_authenticated else[]
        context['categories'] = ProductCategory.objects.all()
        return context


class ShopProductDetailView(DetailView):
    template_name = 'shop/product-detail.html'
    queryset = Product.objects.filter(status=ProductStatus.publish.value)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()

        # آیا محصول مورد علاقه کاربر است؟
        context["is_wished"] = (
            Wishlist.objects.filter(user=self.request.user, product=product).exists()
            if self.request.user.is_authenticated else False
        )

        # نظرات تأیید شده
        reviews = ReviewModel.objects.filter(
            product=product,
            status=ReviewStatusType.accepted.value
        )
        context["reviews"] = reviews

        total = reviews.count()

        # شمارش امتیازها
        rate_counts = {f"rate_{r}": reviews.filter(rate=r).count() for r in range(1, 6)}
        context["reviews_count"] = rate_counts

        # میانگین درصدی امتیازها
        if total:
            context["reviews_avg"] = {
                f"rate_{r}": round((rate_counts[f"rate_{r}"] / total) * 100, 2)
                for r in range(1, 6)
            }
        else:
            context["reviews_avg"] = {f"rate_{r}": 0 for r in range(1, 6)}

        return context

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.product_images.prefetch_related()
        return obj



class AddOrRemoveWishlistView(LoginRequiredMixin,View):

    def post(self, request, *args, **kwargs):
        product_id = request.POST.get('product_id')
        message =''
        if product_id:
            try:
                whishlist_item = Wishlist.objects.get(
                    user=request.user,
                    product_id=product_id,
                )
                whishlist_item.delete()
                message = 'Product Deleted Successfully'
            except Wishlist.DoesNotExist:
                Wishlist.objects.create(
                    user=request.user,
                    product_id=product_id,
                )
                message = 'Product added to Wishlist'
        return JsonResponse({'message': message})





