from django.core.exceptions import FieldError
from .models import Product , ProductStatus

class ProductFilter:

    def __init__(self, request,queryset=None):

        self.request = request
        self.queryset = queryset or Product.objects.filter(
            status = ProductStatus.published.value
        )


    def filter_by_search(self):
        search_q = self.request.GET.get('q')
        if search_q:
            self.queryset = self.queryset.filter(title__icontains=search_q)
        return self


    def filter_by_category(self):
        category_id  = self.request.GET.get('category_id')
        if category_id:
            self.queryset = self.queryset.filter(category__id=category_id)
        return self


    def filter_by_price(self):
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            self.queryset = self.queryset.filter(price__gte=min_price)
        if max_price:
            self.queryset = self.queryset.filter(price__lte=max_price)
        return self


    # # ------------------------------
    # #       BRAND FILTER
    # # ------------------------------
    # def filter_by_brand(self):
    #     """
    #     دریافت brand_id از GET مثل:
    #     ?brand_id=3
    #     """
    #     brand_id = self.request.GET.get("brand_id")
    #     if brand_id:
    #         self.queryset = self.queryset.filter(brand_id=brand_id)
    #     return self
    #
    # # ------------------------------
    # #       COLOR FILTER
    # # ------------------------------
    # def filter_by_color(self):
    #     """
    #     فیلتر رنگ محصول:
    #     ?color=red
    #     """
    #     color = self.request.GET.get("color")
    #     if color:
    #         self.queryset = self.queryset.filter(color__iexact=color)
    #     return self




    def order (self):
        order_by  = self.request.GET.get('order_by')
        if order_by:
            try:
                self.queryset = self.queryset.order_by(order_by)
            except FieldError:
                pass
        return self


    def apply(self):
        return (
            self.filter_by_search()
                .filter_by_category()
                .filter_by_price()
                .order()
                .queryset
        )



