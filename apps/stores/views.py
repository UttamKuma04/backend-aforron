from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Count
from .models import Store, Inventory
from .serializers import StoreSerializer, InventorySerializer
from apps.orders.models import Order
from apps.orders.serializers import OrderSerializer


class StoreViewSet(viewsets.GenericViewSet):
    queryset = Store.objects.all()
    pagination_class = None

    @action(detail=True, methods=['get'])
    def inventory(self, request, pk=None):
        store = get_object_or_404(Store, id=pk)
        queryset = Inventory.objects.filter(store=store) \
            .select_related('product__category') \
            .order_by('product__title')
        serializer = InventorySerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def orders(self, request, pk=None):
        store = get_object_or_404(Store, id=pk)
        queryset = Order.objects.filter(store=store) \
            .annotate(item_count=Count('items')) \
            .order_by('-created_at')
        serializer = OrderSerializer(queryset, many=True)
        return Response(serializer.data)

