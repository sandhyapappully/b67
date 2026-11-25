from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Category_car(models.Model):
    name=models.CharField(max_length=100)
    def __str__(self):
        return self.name
class Products_car(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.FloatField()
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='products')
    category = models.ForeignKey(Category_car, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
class Category_user(models.Model):
    name=models.CharField(max_length=100)
    def __str__(self):
        return self.name

class Products_user(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name=models.CharField(max_length=100)
    description=models.TextField()
    price = models.FloatField()
    Mobile_no=models.IntegerField(default=9746876390)
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='productsuser')
    category = models.ForeignKey(Category_user, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
class FreshProducts_home(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name=models.CharField(max_length=100)
    description=models.TextField()
    price = models.FloatField()
    Mobile_no=models.IntegerField(default=9746876390)
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='productsuser')
    category = models.ForeignKey(Category_user, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
class FreshProducts_home(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name=models.CharField(max_length=100)
    description=models.TextField()
    price = models.FloatField()
    Mobile_no=models.IntegerField(default=9746876390)
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='productsuser')
    category = models.ForeignKey(Category_user, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
class rent(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name=models.CharField(max_length=100)
    description=models.TextField()
    price = models.FloatField()
    Mobile_no=models.IntegerField(default=9746876390)
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='productsuser')
    category = models.ForeignKey(Category_user, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
from django.db import models
from django.contrib.auth.models import User

class Cart(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Products_car,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')

    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return self.product.name
class OLXProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    image=models.ImageField(upload_to="profilepic")

    def __str__(self):
        return self.user.username


class Order(models.Model):

    buyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Products_car,
        on_delete=models.PROTECT
    )

    amount = models.FloatField()

    order_date = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=30,
        default='Pending'
    )

    def __str__(self):
        return str(self.id)


