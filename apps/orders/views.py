from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.stores.models import Store, Inventory
from apps.orders.models import Order, OrderItem
from apps.orders.serializers import (
    OrderCreateSerializer,
    OrderSerializer,
)
from apps.orders.tasks import send_order_confirmation


class OrderViewSet(viewsets.GenericViewSet):

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        store = get_object_or_404(
            Store,
            pk=serializer.validated_data["store_id"]
        )
        order_items = serializer.validated_data["items"]

        with transaction.atomic():
            sufficient = True
            inventory_lookup = {}

            # Perform row locking and stock verification
            for item in order_items:
                inventory = (
                    Inventory.objects
                    .select_for_update()
                    .filter(
                        store=store,
                        product_id=item["product_id"]
                    )
                    .first()
                )
                if not inventory or inventory.quantity < item["quantity_requested"]:
                    sufficient = False
                else:
                    inventory_lookup[item["product_id"]] = inventory

            # Create the order with appropriate status
            order = Order.objects.create(
                store=store,
                status="CONFIRMED" if sufficient else "REJECTED"
            )

            # Create all OrderItem records
            bulk_items = [
                OrderItem(
                    order=order,
                    product_id=item["product_id"],
                    quantity_requested=item["quantity_requested"]
                ) for item in order_items
            ]
            OrderItem.objects.bulk_create(bulk_items)

            # Deduct stock only if all requested items are in stock
            if sufficient:
                for item in order_items:
                    inventory = inventory_lookup[item["product_id"]]
                    inventory.quantity -= item["quantity_requested"]
                    inventory.save(update_fields=["quantity"])

        # Dispatch async Celery confirmation task
        try:
            send_order_confirmation.delay(order.id)
        except Exception:
            pass

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED
        )
