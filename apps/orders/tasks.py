from celery import shared_task
from .models import Order
import logging

logger = logging.getLogger(__name__)


@shared_task
def send_order_confirmation(order_id):
    try:
        order = Order.objects.get(id=order_id)
        msg = f"[Celery] Order #{order_id} -> {order.status}"
        logger.info(msg)
        print(msg)
        return msg
    except Order.DoesNotExist:
        msg = f"[Celery] Order #{order_id} not found"
        logger.error(msg)
        print(msg)
        return msg
