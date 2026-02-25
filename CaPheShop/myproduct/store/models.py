from django.db import models
from django.core.exceptions import ValidationError
import re
class UserRole(models.TextChoices):
    ADMIN = 'admin', 'Quản trị viên'
    MANAGER = 'manager', 'Quản lý'
    STAFF = 'staff', 'Nhân viên'
    CUSTOMER = 'customer', 'Khách hàng'

class Address(models.Model):
    street_address = models.CharField("Số nhà tên đường", max_length=100)
    ward = models.CharField("Phường xã", max_length=30)
    district = models.CharField("Quận huyện", max_length=30)
    city = models.CharField("Tỉnh/Thành phố", max_length=30)

   

    def __str__(self):
        return f"{self.street_address}, {self.ward}, {self.district}, {self.city}"

class Customer(models.Model):
    name = models.CharField(max_length=50, blank=False, default="User")
    phone = models.CharField(max_length=12)
    address = models.ForeignKey(Address, on_delete=models.CASCADE)
    role = models.CharField(max_length=30, choices=UserRole.choices, default=UserRole.CUSTOMER)
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def clean(self):
        #Kiem tra khoang trang
        if self.name.strip():
            raise ValidationError("Tên khách không được để trống")
        
        #Kiểm tra xem name khong duoc la so, khong chua ky tu dat biet

        if not re.match(r'^[a-zA-ZÀ-Ỹà-ỹ\s]+$', self.name):
            raise ValidationError("Tên không khách hàng không đươc chứa ký tự đặt biệt, khoảng trắng, số")
        
        #Kiểm tra số điện thoại đúng định dạng
        if not re.match(r'^\d{10,11}$',self.phone):
            raise ValidationError("Số điện thoại cân đúng định dạng")

    def __str__(self):
        return self.name

class Staff(models.Model):
    name = models.CharField(max_length=50, blank=False)
    phone = models.CharField(max_length=12, blank=False)
    email = models.EmailField(max_length=100, blank=False)
    address = models.ForeignKey(Address, on_delete=models.CASCADE)
    role = models.CharField(max_length=30, choices=UserRole.choices, default=UserRole.STAFF)
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def clean(self):
        #Kiểm tra định dạng khi người dùng nhập khoản cách
        if self.name.strip():
            raise ValidationError("Tên khong được bỏ trống")
        
        #Kiểm tra name đúng định dạng
        if not re.match(r'^[a-zA-ZÀ-Ỹà-ỹ\s]+$', self.name):
            raise ValidationError("Tên không không đươc chứa ký tự đặt biệt, khoảng trắng, số")
        
        #Kiểm tra đinh dạng phone
        if not re.match(r'^\d{10,11}$',self.phone):
            raise ValidationError("Số điện thoại phải đúng định dạng")

    def __str__(self):
        return self.name

class Promotion(models.Model):
    name = models.CharField(max_length=255)  # Tên chương trình khuyến mãi
    discount_percent = models.IntegerField()  # Phần trăm giảm giá
    start_date = models.DateTimeField()  # Ngày bắt đầu
    end_date = models.DateTimeField()  # Ngày kết thúc
    description = models.TextField(blank=True, null=True)  # Mô tả
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def claen(self):
        if self.name.strip():
            raise ValidationError("Tên chương trình không được dùng khoản trắng")
        
        if not re.match(r'^[a-zA-ZÀ-Ỹà-ỹ\s]+$', self.name):
            raise ValidationError("Tên chương trình khong được có ký tự đặt biêt, số")
        if not (0<self.discount_percent<100):
            raise ValidationError("Giam gia phai nam trong lon hon 0 va be hon 100")
        
        if not self.start_date>self.end_date:
            raise ValidationError("Ngay bắt đầu phải bé hơn ngày kết thúc")
    def __str__(self):
        return self.name

class Category(models.Model):
    name=models.CharField(max_length=50,blank=False)
    def clean(self):
        if self.name.strip():
            raise ValidationError("Tên chương trình không được dùng khoản trắng")
        
        if not re.match(r'^[a-zA-ZÀ-Ỹà-ỹ\s]+$', self.name):
            raise ValidationError("Tên chương trình khong được có ký tự đặt biêt, số")
        
    def __str__(self):
        return self.name
    
class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=False)

    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=1)

    # Liên kết với Promotion và Category
    promotion = models.ForeignKey(Promotion, null=True, blank=True, on_delete=models.SET_NULL)
    promotion_name = models.CharField(max_length=255, null=True, blank=True)

    category = models.ForeignKey(Category, null=True, blank=False, on_delete=models.SET_NULL)
    category_name = models.CharField(max_length=255, null=True, blank=True)

    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if self.category:
            self.category_name = self.category.name
        if self.promotion:
            self.promotion_name = self.promotion.name
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='product_images/')
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.product.name

class Oder(models.Model):
    STATUS_CHOICES = [
        ('create', 'Khởi tạo'),
        ('waitingforpayment', 'Chờ thanh toán'),
        ('paid', 'Đã thanh toán'),
        ('cancelled', 'Hủy thanh toán'),
    ]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=False,default=1)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, blank=False,default='create')
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.pk)

class OderDetail(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    oder = models.ForeignKey(Oder, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0, blank=False,)
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=False,default=1)
    money = models.DecimalField(max_digits=10, decimal_places=2, blank=False,default=1)
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.pk)

class Supplier(models.Model):
    name = models.CharField(max_length=50, blank=False)
    phone = models.CharField(max_length=12, blank=False)
    email = models.EmailField(max_length=50, blank=False)
    address = models.ForeignKey(Address, on_delete=models.CASCADE)
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def clean(self):
        #Kiểm tra định dạng khi người dùng nhập khoản cách
        if self.name.strip():
            raise ValidationError("Tên khong được bỏ trống")
        
        #Kiểm tra name đúng định dạng
        if not re.match(r'^[a-zA-ZÀ-Ỹà-ỹ\s]+$', self.name):
            raise ValidationError("Tên không không đươc chứa ký tự đặt biệt, khoảng trắng, số")
        
        #Kiểm tra đinh dạng phone
        if not re.match(r'^\d{10,11}$',self.phone):
            raise ValidationError("Số điện thoại phải đúng định dạng")

    def __str__(self):
        return self.name

class GoodsReceiptNote(models.Model):#phiếu nhập 
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    money = models.DecimalField(max_digits=10, decimal_places=2, blank=False,default=1)
    create_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.pk)

class Ingredient(models.Model):#nguyên liệu
    UNIT_CHOICES = [
        ('kilogram', 'Kg'),
        ('liter', 'Lít'),
        ('piece', 'Cái'),
        ('box', 'Hộp'),
        ('carton', 'Thùng'),
    ]
    name = models.CharField(max_length=50, blank=True)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, blank=True)

    def __str__(self):
        return self.name

class GoodsReceiptNoteDetail(models.Model):#Chi tiết nguyên liệu
    receipt = models.ForeignKey(GoodsReceiptNote, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0, blank=False)
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=False,default=1)
    money = models.DecimalField(max_digits=10, decimal_places=2, blank=False,default=1)
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.pk)

class DetailProductIngredient(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0)

    def __str__(self):
        return str(self.pk)
