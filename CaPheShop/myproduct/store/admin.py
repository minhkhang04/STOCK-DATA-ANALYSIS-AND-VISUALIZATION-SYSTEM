from django.contrib import admin
from .models import Product, Promotion

@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ('name', 'discount_percent', 'start_date', 'end_date', 'description')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'original_price', 'price', 'promotion', 'description')
    search_fields = ('name', 'description')
    list_filter = ('promotion',)
    ordering = ('-price',)

# # Định nghĩa một model admin tùy chỉnh
# @admin.register(YourModel)  # Thay YourModel bằng model bạn muốn
# class YourModelAdmin(admin.ModelAdmin):
#     list_display = ('custom_button',)  # Thêm cột để hiển thị nút

#     def custom_button(self, obj):
#         return format_html(
#             '<a class="button" style="background-color: #79aec8; color: white; padding: 5px 10px; border-radius: 4px;" href="#">MyP</a>'
#         )
#     custom_button.short_description = 'Action'  # Tên cột trong admin