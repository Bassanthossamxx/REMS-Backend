# Owners API Documentation

This document describes the Owners endpoints, request/response shapes, validation, and examples for frontend integration.

## Base URL
- All endpoints below are prefixed with: `baseurl/api/`

## Authentication & Permissions
- Authorization header: `Authorization: Bearer <token>`
- Permissions: Admin-only (non-admin users receive 403 Forbidden)

Common error codes

| Code | Meaning                                      |
|------|----------------------------------------------|
| 401  | Unauthorized: Missing/invalid token          |
| 403  | Forbidden: Authenticated but not admin       |
| 404  | Not Found                                    |

## Content types and data types
- Requests: `application/json`
- Responses: `application/json`
- Decimals are serialized as strings (e.g., `"150.00"`, `"4.5"`).
- Dates: `yyyy-mm-dd` (e.g., unit rent_start/rent_end)
- DateTime: ISO 8601 with timezone (e.g., `2025-10-26T10:00:00Z` for date_joined/updated_at)

## Pagination
- Page-number pagination with default page size = 20
- Query param: `page`
- Response wrapper: `{ count, next, previous, results }`

## Enums

Unit status options

| Value          | Label           |
|----------------|-----------------|
| available      | Available       |
| occupied       | Occupied        |
| in_maintenance | In Maintenance  |

---

## Owner object (response shape)

Fields present in list and detail responses:

| Field           | Type            | Notes |
|-----------------|-----------------|-------|
| id              | integer         | Primary key |
| full_name       | string          | Unique; required; max 255 chars |
| phone           | string          | Unique; required; max 20 chars |
| email           | string or null  | Unique if provided; must be valid email |
| address         | string or null  | Optional |
| rate            | decimal string  | One decimal place; range 1.0–5.0; default `"5.0"` |
| date_joined     | datetime        | Read-only |
| updated_at      | datetime        | Read-only |
| units_count     | integer         | Computed |
| total_revenue   | decimal string  | Computed; owner’s share across all rents |
| monthly_revenue | decimal string  | Computed; current calendar month only |
| units           | array<object>   | Computed; summary of each owned unit |

Unit summary object (inside `units`):

| Field         | Type            | Notes |
|---------------|-----------------|-------|
| id            | integer         | Unit id |
| name          | string          | Unit name |
| status        | string          | One of the unit status options |
| price_per_day | decimal string  | Unit daily price |
| tenant_name   | string or null  | Active tenant if any, else latest tenant |
| rent_price    | decimal string or null | From active/latest rent |
| rent_start    | date or null    | From active/latest rent |
| rent_end      | date or null    | From active/latest rent |
| address       | string          | Unit location text |
| city_name     | string or null  | Related city name |
| district_name | string or null  | Related district name |
| location_url  | string (URL)    | Validated map URL |
| cover_photo   | string (URL) or null | First image URL if any |

Revenue calculation notes
- total_revenue: Sum of `rent.total_amount * (unit.owner_percentage / 100)` across all rents of the owner’s units (2 decimals).
- monthly_revenue: Same formula but only for rents created in the current month (`Rent.created_at`).

Validation rules
- `full_name`, `phone`, `email` must be unique across owners (email optional; multiple nulls allowed at DB level).
- `rate` must be between 1.0 and 5.0 inclusive (one decimal place stored by the DB).

---

## Endpoints overview

| Method | Path               | Description            | Auth | Pagination |
|--------|--------------------|------------------------|------|------------|
| GET    | /owners/           | List owners            | Yes  | Yes        |
| POST   | /owners/           | Create owner           | Yes  | No         |
| GET    | /owners/{id}/      | Retrieve owner         | Yes  | No         |
| PUT    | /owners/{id}/      | Update owner (full)    | Yes  | No         |
| PATCH  | /owners/{id}/      | Update owner (partial) | Yes  | No         |
| DELETE | /owners/{id}/      | Delete owner           | Yes  | No         |

Search
- `GET /owners/?search=<text>` performs case-insensitive partial match on `full_name`.

---

## List Owners
`GET /owners/`

Headers
- `Authorization: Bearer <token>`

Query parameters

| Name | Type    | Required | Notes |
|------|---------|----------|-------|
| page | integer | No       | 1-based page index |
| search | string | No      | icontains on `full_name` |

Response 200
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 12,
      "full_name": "John Doe",
      "phone": "+15551234567",
      "email": "john@example.com",
      "address": "123 Main St, City",
      "rate": "4.5",
      "date_joined": "2025-10-10T09:43:12Z",
      "updated_at": "2025-10-21T19:05:30Z",
      "units_count": 2,
      "total_revenue": "13500.00",
      "monthly_revenue": "4500.00",
      "units": [
        {
          "id": 101,
          "name": "Unit A-11",
          "status": "occupied",
          "price_per_day": "150.00",
          "tenant_name": "Alice Smith",
          "rent_price": "3000.00",
          "rent_start": "2025-10-01",
          "rent_end": "2025-10-20",
          "address": "Near Central Park",
          "city_name": "Cairo",
          "district_name": "Nasr City",
          "location_url": "https://maps.example.com/?q=...",
          "cover_photo": "https://example.com/media/units/unit_a11.jpg"
        }
      ]
    }
  ]
}
```

Errors
- 401 Unauthorized → `{ "detail": "Authentication credentials were not provided." }`
- 403 Forbidden → `{ "detail": "You do not have permission to perform this action." }`

---

## Create Owner
`POST /owners/`

Headers
- `Authorization: Bearer <token>`
- `Content-Type: application/json`

Request body
```json
{
  "full_name": "John Doe",
  "phone": "+15551234567",
  "email": "john@example.com",
  "address": "123 Main St, City",
  "rate": 4.5
}
```

Notes
- `rate` is optional; defaults to 5.0 when omitted. Must be between 1.0 and 5.0 inclusive.

Response 201
```json
{
  "id": 12,
  "full_name": "John Doe",
  "phone": "+15551234567",
  "email": "john@example.com",
  "address": "123 Main St, City",
  "rate": "4.5",
  "date_joined": "2025-10-10T09:43:12Z",
  "updated_at": "2025-10-21T19:05:30Z",
  "units_count": 0,
  "total_revenue": "0.00",
  "monthly_revenue": "0.00",
  "units": []
}
```

Validation errors (400)
- Duplicate phone
```json
{ "phone": ["owner with this phone already exists."] }
```
- Duplicate email
```json
{ "email": ["owner with this email already exists."] }
```
- Duplicate full_name
```json
{ "full_name": ["owner with this full name already exists."] }
```
- Invalid email
```json
{ "email": ["Enter a valid email address."] }
```
- Invalid rate
```json
{ "rate": ["Rate must be between 1.0 and 5.0."] }
```

Other errors
- 401 Unauthorized, 403 Forbidden

---

## Retrieve Owner
`GET /owners/{id}/`

Headers
- `Authorization: Bearer <token>`

Response 200
- Full Owner object (same shape as list item)

Errors
- 401 Unauthorized, 403 Forbidden
- 404 Not Found → `{ "detail": "Not found." }`

---

## Update Owner (Full)
`PUT /owners/{id}/`

Headers
- `Authorization: Bearer <token>`
- `Content-Type: application/json`

Request body (send all mutable fields)
```json
{
  "full_name": "John Doe",
  "phone": "+15557654321",
  "email": "john.new@example.com",
  "address": "456 Market Rd, New City",
  "rate": 3.5
}
```

Response 200
- Full Owner object

Errors
- 400 Bad Request on uniqueness violations, invalid email, or invalid `rate`
- 401 Unauthorized, 403 Forbidden, 404 Not Found

---

## Update Owner (Partial)
`PATCH /owners/{id}/`

Headers
- `Authorization: Bearer <token>`
- `Content-Type: application/json`

Request body (example)
```json
{ "rate": 2.5 }
```

Response 200
- Full Owner object

Errors
- 400 Bad Request on invalid field values
- 401 Unauthorized, 403 Forbidden, 404 Not Found

---

## Delete Owner
`DELETE /owners/{id}/`

Headers
- `Authorization: Bearer <token>`

Response
- 204 No Content (empty body)

Errors
- 401 Unauthorized, 403 Forbidden, 404 Not Found

---

## Additional frontend notes & edge cases
- Decimals are returned as strings in responses; send as strings or numbers in requests.
- `units` in list/detail is included for convenience and may be a large payload for owners with many units.
- `tenant_name` in `units` selects the active rent (today) if available, otherwise the latest rent.
- `cover_photo` is the first unit image URL if present; otherwise null. Image URLs are produced from Django ImageField and served via MEDIA_URL (e.g., `/media/units/<filename>.jpg`) or your configured storage/CDN (e.g., ImageKit).
- Multiple `null` emails are permitted at the DB level even with a unique email column.

---
#### all rights back to bassanthossamxx
