# Mini E-commerce Backend

FastAPI assessment project with PostgreSQL, layered architecture, soft delete, filtering, sorting, and pagination.

## Project Structure

```text
.
├── app/
│   ├── main.py
│   ├── routers/
│   │   ├── categories.py
│   │   └── products.py
│   ├── repository/
│   │   ├── categories_repository.py
│   │   └── products_repository.py
│   ├── models/
│   │   ├── category.py
│   │   └── product.py
│   ├── schemas/
│   │   ├── category.py
│   │   └── product.py
│   ├── services/
│   │   ├── category_service.py
│   │   └── product_service.py
│   ├── database/
│   │   └── connection.py
│   └── utils/
│       └── response.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. Activate the compatible virtual environment:

```bash
source .venv_py39/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

Note: the pre-existing `.venv` in this workspace uses Python 3.14, which currently fails on `pydantic-core` for this FastAPI stack. I created `.venv_py39` with Python 3.9 so the project installs cleanly.

3. Create a PostgreSQL database:

```sql
CREATE DATABASE fastapi_assessment;
```

4. Copy the env example and update database credentials if needed:

```bash
cp .env.example .env
```

5. Run the server:

```bash
uvicorn app.main:app --reload
```

## API Endpoints

### Categories

- `POST /categories`
- `GET /categories`

### Products

- `POST /products`
- `GET /products`
- `GET /products/{product_id}`
- `PUT /products/{product_id}`
- `DELETE /products/{product_id}`

## Supported Product Query Parameters

- `page`
- `limit`
- `search`
- `category_id`
- `min_price`
- `max_price`
- `sort_by=price|created_at`
- `order=asc|desc`

## Example Product Listing

```http
GET /products?page=1&limit=10&search=phone&category_id=1&min_price=100&max_price=500&sort_by=price&order=asc
```

## Response Format

### Success

```json
{
  "success": true,
  "statusCode": 200,
  "message": "Data fetched successfully",
  "error": null,
  "data": {}
}
```

### Error

```json
{
  "success": false,
  "statusCode": 400,
  "message": "Error message",
  "error": "Error details",
  "data": null
}
```
