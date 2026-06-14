from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    inventory_quantity = serializers.IntegerField(read_only=True, required=False, allow_null=True)

    class Meta:
        model = Product
        fields = ['id', 'title', 'description', 'price', 'category', 'category_name', 'created_at', 'inventory_quantity']

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        if not hasattr(instance, 'inventory_quantity') or getattr(instance, 'inventory_quantity') is None:
            rep.pop('inventory_quantity', None)
        return rep
