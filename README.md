# Aforro Backend Application

A scalable backend implementation built with **Django**, **Django REST Framework (DRF)**, **Celery**, and **Redis**. The system provides order management, inventory tracking, product search, caching, rate limiting, and asynchronous task processing with concurrency-safe inventory updates.

---

## Application Architecture 

![Application architecture](images/project_overview.png)

## Product Search Flow

![Product Search Flow](images/product_search.png)

## Order Creation Flow

![Order Creation Flow](images/order_creation.png)

# Setup Instructions

## Prerequisites

* Python 3.11+
* Docker & Docker Compose
* Redis
* Git

## Local Installation

### Clone Repository

```bash
git clone https://github.com/UttamKuma04/backend-aforron.git
cd Aforro_backend
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate environment:

**Windows**

```bash
venv\Scripts\activate
```

**Linux/macOS**

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Apply Migrations

```bash
python manage.py migrate
```

### Seed Sample Data

```bash
python manage.py seed_data
```

### Start Development Server

```bash
python manage.py runserver
```

### Start Celery Worker

Open another terminal:

```bash
celery -A Aforro_backend worker -l info
```

Application URL:

```text
http://localhost:8000
```

---

# Docker Usage

## Build & Run

```bash
docker-compose up --build
```

## Run in Background

```bash
docker-compose up -d
```

## Stop Services

```bash
docker-compose down
```

## View Logs

```bash
docker-compose logs -f
```

## Run Migrations

```bash
docker-compose exec web python manage.py migrate
```

The Docker stack includes:

* Django Application
* Redis Cache/Broker
* Celery Worker

---

# Sample API Requests

## 1. Create Order

### Request

```http
POST /orders/
Content-Type: application/json

{
  "store_id": 1,
  "items": [
    {
      "product_id": 10,
      "quantity_requested": 2
    }
  ]
}
```

### Success Response

```json
{
  "id": 1,
  "status": "CONFIRMED"
}
```

---

## 2. Store Inventory

```http
GET /stores/1/inventory/
```

### Response

```json
[
  {
    "product_title": "Sample Product",
    "price": "10.99",
    "quantity": 25
  }
]
```

---

## 3. Store Orders

```http
GET /stores/1/orders/
```

### Response

```json
[
  {
    "id": 1,
    "status": "CONFIRMED",
    "item_count": 2
  }
]
```

---

## 4. Product Search

```http
GET /api/search/products/?q=chicken&store_id=1
```

### Response

```json
{
  "count": 7,
  "results": [...]
}
```

---

## 5. Product Suggestions

```http
GET /api/search/suggest/?q=chicken
```

### Response

```json
{
  "suggestions": [
    "Chicken Soup",
    "Chicken Breast"
  ]
}
```

---

# Notes on Caching & Async Logic

## Redis Caching

### Product Search Cache

* Search results are cached for 5 minutes.
* Cache key is generated from normalized query parameters.
* Reduces repeated database queries.

### Autocomplete Cache

* Suggestions are cached for 5 minutes.
* Frequently searched terms are served directly from Redis.

### Cache Invalidation

* Cache entries automatically expire using TTL.
* Fresh results are generated after expiration.

## Rate Limiting

Implemented using Redis.

### Limits

| Endpoint       | Limit                 |
| -------------- | --------------------- |
| Product Search | 30 requests/minute/IP |
| Suggestions    | 20 requests/minute/IP |

When the limit is exceeded:

```json
{
  "error": "Rate limit exceeded"
}
```

## Celery Asynchronous Processing

Celery is configured with Redis as the message broker.

### Current Async Task

* Order confirmation processing

### Flow

1. Order created successfully.
2. API returns response immediately.
3. Celery task is queued.
4. Worker processes task in background.

---

# Scalability Considerations

## Query Optimization

### Inventory Endpoint

Uses:

```python
select_related()
```

to fetch related product and category data in a single query.

### Orders Endpoint

Uses:

```python
annotate()
```

for item counts directly at database level.

### Product Search

Uses optimized joins and annotations for inventory information.

---

## Concurrency Control

Inventory updates are protected using:

```python
transaction.atomic()
```

and

```python
select_for_update()
```

---

## Performance Optimizations

### Redis

* Search caching
* Autocomplete caching
* Rate limiting

### Pagination

Search results are paginated to reduce payload size and database load.

### Background Processing

Celery processes asynchronous tasks in the background using Redis as the message broker, preventing long-running operations from blocking API requests.

![Celery Worker Output](images/celery_worker.png)

---

## Reliability

### Redis Failure Handling

If Redis becomes unavailable:

* APIs continue functioning
* Database is used as fallback
* System remains operational

### Dockerized Architecture

Services are isolated and independently scalable:

* Web Application
* Redis
* Celery Worker

This allows horizontal scaling by increasing worker or application instances as traffic grows.