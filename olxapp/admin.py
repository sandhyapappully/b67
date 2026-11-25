from django.contrib import admin
from .models import Category_car, Products_car,Category_user,Products_user,FreshProducts_home,rent,Cart,OLXProfile,Order

admin.site.register(Category_car)
admin.site.register(Products_car)
admin.site.register(Category_user)
admin.site.register(Products_user)
admin.site.register(FreshProducts_home)
admin.site.register(rent)
admin.site.register(Cart)
admin.site.register(OLXProfile)
admin.site.register(Order)