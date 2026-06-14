from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, F
from django.core.cache import cache
from apps.products.models import Product
from apps.products.serializers import ProductSerializer
import logging

logger = logging.getLogger(__name__)


class SearchViewSet(viewsets.GenericViewSet):
    serializer_class = ProductSerializer

    def get_queryset(self):
        request = self.request
        q = request.GET.get('q', '')
        category = request.GET.get('category')
        price_min = request.GET.get('price_min')
        price_max = request.GET.get('price_max')
        store_id = request.GET.get('store_id')
        in_stock = request.GET.get('in_stock')
        sort = request.GET.get('sort', 'relevance')

        qs = Product.objects.select_related('category').all()

        if q:
            qs = qs.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(category__name__icontains=q)
            )
        if category:
            qs = qs.filter(category_id=category)
        if price_min:
            qs = qs.filter(price__gte=price_min)
        if price_max:
            qs = qs.filter(price__lte=price_max)

        if store_id:
            if in_stock and in_stock.lower() in ['true', '1', 'yes']:
                qs = qs.filter(inventories__store_id=store_id, inventories__quantity__gt=0)
            else:
                qs = qs.filter(inventories__store_id=store_id)
            # Annotate with inventory quantity for this store (no extra query)
            qs = qs.annotate(inventory_quantity=F('inventories__quantity'))
        elif in_stock and in_stock.lower() in ['true', '1', 'yes']:
            qs = qs.filter(inventories__quantity__gt=0).distinct()

        if sort == 'price':
            qs = qs.order_by('price', 'id')
        elif sort == 'newest':
            qs = qs.order_by('-created_at', 'id')
        else:
            qs = qs.order_by('id')

        return qs

    @action(detail=False, methods=['get'], url_path='products')
    def products(self, request):
        # Redis-based rate limiting: 30 requests per minute per IP
        ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        key = f"rl:products:{ip}"

        try:
            count = cache.get(key, 0)
            if count >= 30:
                return Response({'error': 'Rate limit exceeded'}, status=429)
            cache.set(key, count + 1, timeout=60)
        except Exception as e:
            logger.warning(f"Cache connection issue: {e}")

        # Normalize and sort query parameters for deterministic caching
        params = sorted(request.GET.items())
        norm_qs = "&".join(f"{k}={v}" for k, v in params)
        cache_key = f"products:cache:{norm_qs}"

        try:
            cached_data = cache.get(cache_key)
            if cached_data is not None:
                return Response(cached_data)
        except Exception as e:
            logger.warning(f"Cache connection issue: {e}")

        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response = self.get_paginated_response(serializer.data)
            try:
                cache.set(cache_key, response.data, timeout=300)
            except Exception as e:
                logger.warning(f"Cache connection issue: {e}")
            return response

        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        try:
            cache.set(cache_key, response_data, timeout=300)
        except Exception as e:
            logger.warning(f"Cache connection issue: {e}")
        return Response(response_data)

    @action(detail=False, methods=['get'], url_path='suggest')
    def suggest(self, request):
        # Redis-based rate limiting: 20 requests per minute per IP
        ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        key = f"rl:suggest:{ip}"

        try:
            count = cache.get(key, 0)
            if count >= 20:
                return Response({'error': 'Rate limit exceeded'}, status=429)
            cache.set(key, count + 1, timeout=60)
        except Exception as e:
            logger.warning(f"Cache connection issue: {e}")

        q = request.GET.get('q', '')
        if len(q) < 3:
            return Response({'error': 'Minimum 3 characters required'}, status=400)

        suggest_cache_key = f"suggest:{q.lower()}"
        try:
            cached_suggestions = cache.get(suggest_cache_key)
            if cached_suggestions is not None:
                return Response({'suggestions': cached_suggestions})
        except Exception as e:
            logger.warning(f"Cache connection issue: {e}")

        # Prefix matches appear before general contains matches
        prefix = list(
            Product.objects.filter(title__istartswith=q)
            .values_list('title', flat=True)[:5]
        )
        general = list(
            Product.objects.filter(title__icontains=q)
            .exclude(title__istartswith=q)
            .values_list('title', flat=True)[:5]
        )

        suggestions = list(dict.fromkeys(prefix + general))[:10]
        
        try:
            cache.set(suggest_cache_key, suggestions, timeout=300)
        except Exception as e:
            logger.warning(f"Cache connection issue: {e}")

        return Response({'suggestions': suggestions})

