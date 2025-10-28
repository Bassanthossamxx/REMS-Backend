# Tenants API Documentation

This document describes the Tenants domain endpoints exposed under baseurl/api/. It’s tailored for frontend integration and includes exact request bodies, response shapes, enums, pagination, and edge cases.

## Base URL
- All endpoints below are prefixed with: `baseurl/api/`

## Authentication & Permissions
- All endpoints require authentication and `IsAdminUser` permission.
- Use JWT in the Authorization header: `Authorization: Bearer <access_token>`

Common error codes

| Code | Meaning                                      |
|------|----------------------------------------------|
| 401  | Unauthorized: Missing/invalid token          |
| 403  | Forbidden: Authenticated but not admin       |

## Data types and enums (frontend notes)
- Dates: `yyyy-mm-dd` (e.g., `2025-10-26`)
- DateTime: ISO 8601 with timezone (e.g., `2025-10-26T10:00:00Z`)
- Decimal fields (e.g., `total_amount`, `rate`): Returned as strings by DRF (e.g., `"12000.00"`, `"4.5"`). In reviews list, the review rate is returned as a number per implementation.

Enums

| Field                              | Allowed values                                   |
|------------------------------------|--------------------------------------------------|
| Tenant.status (lifecycle)          | `active` · `completed` · `inactive`              |
| Rent.payment_status                | `paid` · `pending` · `overdue`                   |
| Rent.status (lifecycle)            | `active` · `expired` · `pending` · `canceled`    |
| Rent.payment_method                | `cash` · `bank_transfer` · `credit_card` · `online_payment` |

## Pagination
- Default: PageNumberPagination with `page_size=20`
- Paginated responses use: `{ count, next, previous, results }`

Query params

| Name      | Description                |
|-----------|----------------------------|
| page      | Page number                |
| page_size | Items per page             |

---

## Tenants

### List tenants
`GET /tenants/`

Retrieve a paginated list of tenants, each with a computed nearest/current `rent_info`.

Query parameters

| Name       | Description                                                                                                                                       |
|------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| full_name  | icontains match on tenant full name                                                                                                               |
| search     | case-insensitive search across tenant name and related unit name                                                                                  |
| status     | rent-derived filter over a tenant’s rents. Allowed: `active` (date range includes today), `completed` (paid rent finished), `overdue` (past-due), `pending` (otherwise) |
| page       | pagination control                                                                                                                                |
| page_size  | pagination control                                                                                                                                |

Notes
- The item `status` field is the tenant lifecycle status (`active`|`completed`|`inactive`), recalculated on the fly.
- `rent_info` selection algorithm: active today > next upcoming > latest past; `null` if no rents.

Response (200)
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "full_name": "John Doe",
      "email": "john.doe@example.com",
      "phone": "1234567890",
      "rate": "4.5",
      "address": "123 Main St",
      "status": "active",
      "rent_info": {
        "id": 10,
        "unit": 3,
        "tenant": 1,
        "rent_start": "2025-01-01",
        "rent_end": "2025-12-31",
        "total_amount": "12000.00",
        "payment_status": "paid",
        "payment_method": "credit_card",
        "payment_date": "2025-01-01T10:00:00Z",
        "status": "active",
        "notes": null,
        "attachment": null,
        "created_at": "2025-01-02T10:00:00Z",
        "unit_name": "Unit A",
        "unit_type": "Apartment",
        "tenant_name": "John Doe",
        "tenant_email": "john.doe@example.com",
        "tenant_phone": "1234567890",
        "duration": "12 months",
        "cover_image": "https://example.com/media/units/unit-a.jpg"
      }
    }
  ]
}
```

Edge cases
- `rent_info` is `null` if the tenant has no rents.
- `cover_image` is `null` if the unit has no images.

---

### Retrieve tenant details
`GET /tenants/{id}/`

Returns the tenant with full rent history and reviews.

Response (200)
```json
{
  "id": 1,
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "1234567890",
  "rate": "4.3",
  "address": "123 Main St",
  "status": "active",
  "rent_info": {
    "id": 10,
    "unit": 3,
    "tenant": 1,
    "rent_start": "2025-01-01",
    "rent_end": "2025-12-31",
    "total_amount": "12000.00",
    "payment_status": "paid",
    "payment_method": "credit_card",
    "payment_date": "2025-01-01T10:00:00Z",
    "status": "active",
    "notes": null,
    "attachment": null,
    "created_at": "2025-01-02T10:00:00Z",
    "unit_name": "Unit A",
    "unit_type": "Apartment",
    "tenant_name": "John Doe",
    "tenant_email": "john.doe@example.com",
    "tenant_phone": "1234567890",
    "duration": "12 months",
    "cover_image": "https://example.com/media/units/unit-a.jpg"
  },
  "rents": [
    {
      "id": 10,
      "unit_name": "Unit A",
      "cover_image": "https://example.com/media/units/unit-a.jpg",
      "rent_start": "2025-01-01",
      "rent_end": "2025-12-31",
      "total_amount": "12000.00",
      "payment_status": "paid"
    }
  ],
  "reviews": [
    { "comment": "Great tenant", "rate": 4.5, "date": "2025-10-25" },
    { "comment": "Paid on time", "rate": 5.0, "date": "2025-10-20" }
  ]
}
```

Notes
- `rate` is the tenant average across all reviews (auto-recalculated on review create/update/delete). Default is `5.0` when no reviews.
- `reviews[].rate` is returned as a number; `reviews[].date` is creation date (does not change on updates).
- `rents[]` always includes `cover_image` if available, else `null`.

Errors
- 404 Not Found: `{ "detail": "Not found." }`

---

### Create tenant
`POST /tenants/`

Request body
```json
{
  "full_name": "Jane Doe",
  "phone": "0987654321",
  "email": "jane.doe@example.com",
  "address": "456 Elm St"
}
```

Notes
- `rate` is read-only and cannot be set by clients. It defaults to `"5.0"` and updates based on reviews.

Response (201)
```json
{
  "id": 2,
  "full_name": "Jane Doe",
  "email": "jane.doe@example.com",
  "phone": "0987654321",
  "rate": "5.0",
  "address": "456 Elm St",
  "status": "inactive",
  "rent_info": null
}
```

Validation errors (400)
- Missing `full_name` or `phone`
```json
{
  "full_name": ["This field is required."],
  "phone": ["This field is required."]
}
```

---

### Update tenant
`PUT/PATCH /tenants/{id}/`

Request body (example PATCH)
```json
{
  "full_name": "Jane Smith",
  "email": "jane.smith@example.com"
}
```

Notes
- `rate` must NOT be sent (read-only).

Response (200)
```json
{
  "id": 2,
  "full_name": "Jane Smith",
  "email": "jane.smith@example.com",
  "phone": "0987654321",
  "rate": "5.0",
  "address": "456 Elm St",
  "status": "inactive",
  "rent_info": null
}
```

Errors
- 404 Not Found
- 400 Validation error (same shape as create)

---

### Delete tenant
`DELETE /tenants/{id}/`

Response
- 204 No Content (empty body)

Errors
- 404 Not Found

---

## Reviews

### List reviews
`GET /tenants/reviews/`

Retrieves a paginated list of reviews.

Query parameters

| Name      | Description                                          |
|-----------|------------------------------------------------------|
| tenant    | Filter by tenant id (optional)                       |
| search    | icontains over tenant full name and review comment   |
| page      | pagination control                                   |
| page_size | pagination control                                   |

Response (200)
```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "tenant": 1,
      "comment": "Great tenant",
      "rate": 4.5,
      "date": "2025-10-25"
    },
    {
      "id": 2,
      "tenant": 2,
      "comment": "Paid on time",
      "rate": 5.0,
      "date": "2025-10-20"
    }
  ]
}
```

---

### Create review
`POST /tenants/reviews/`

Request body
```json
{
  "tenant": 1,
  "comment": "Excellent tenant",
  "rate": 5.0
}
```

Response (201)
```json
{
  "id": 3,
  "tenant": 1,
  "comment": "Excellent tenant",
  "rate": 5.0,
  "date": "2025-10-26"
}
```

Validation errors (400)
- Rate out of range
```json
{ "rate": ["Ensure this value is less than or equal to 5."] }
```
- Missing required fields
```json
{ "tenant": ["This field is required."], "rate": ["This field is required."] }
```

---

### Retrieve review
`GET /tenants/reviews/{id}/`

Response (200)
```json
{
  "id": 1,
  "tenant": 1,
  "comment": "Great tenant",
  "rate": 4.5,
  "date": "2025-10-25"
}
```

Errors
- 404 Not Found

---

### Update review
`PUT/PATCH /tenants/reviews/{id}/`

Request body (example PATCH)
```json
{
  "comment": "Updated comment",
  "rate": 4.0
}
```

Response (200)
```json
{
  "id": 1,
  "tenant": 1,
  "comment": "Updated comment",
  "rate": 4.0,
  "date": "2025-10-25"
}
```

Errors
- 400 Validation error (same shape as create)
- 404 Not Found

---

### Delete review
`DELETE /tenants/reviews/{id}/`

Response
- 204 No Content (empty body)

Errors
- 404 Not Found

---

## Additional frontend notes and edge cases
- Tenant rate semantics
  - Tenant.rate defaults to "5.0" when there are no reviews.
  - It’s recalculated and rounded to 1 decimal on review create/update/delete; clients cannot set it.
- Decimal handling
  - DRF returns decimal fields as strings; expect strings for tenant.rate and rents.total_amount.
  - Review.rate is returned as a number in the reviews list/detail payloads.
- Images
  - cover_image is the first image URL of the unit, or null when no images exist.
  - Image URLs are produced from Django ImageField and served via MEDIA_URL (e.g., `/media/units/<filename>.jpg`) or your configured storage/CDN (e.g., ImageKit). Clients should treat them as opaque URLs.
- rent_info selection
  - The nearest/current rent is chosen by: active today > next upcoming > latest past.
- status filtering vs. tenant lifecycle status
  - The status query parameter filters by a derived status from individual rents (active|completed|overdue|pending), not by the tenant.status lifecycle field. The tenant.status field in responses remains the lifecycle value (active|completed|inactive).
- Common errors
  - 401 { "detail": "Authentication credentials were not provided." }
  - 403 { "detail": "You do not have permission to perform this action." }
  - 404 { "detail": "Not found." }

---
All rights Back to Bassanthossamxx.
