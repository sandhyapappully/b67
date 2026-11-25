from rest_framework import serializers
from .models import Products_car,Order

class Products_carSerializer(serializers.ModelSerializer):
    class Meta:
        model = Products_car
        fields = '__all__'
class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Products_car
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['buyer', 'order_date']
