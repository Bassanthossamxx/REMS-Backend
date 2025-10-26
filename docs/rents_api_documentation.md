# Rents API Documentation

This document describes the Rents API for the frontend: endpoints, required vs optional fields, validation rules, edge cases, and request/response examples. All endpoints are admin-only.

## Base URL
- All endpoints below are prefixed with: `baseurl/api/`

## Authentication and Permissions
- All endpoints require an authenticated admin user (`IsAdminUser`).
- Use JWT header: `Authorization: Bearer <access_token>`.

Common error codes

| Code | Meaning                                      |
|------|----------------------------------------------|
| 401  | Unauthorized: Missing/invalid token          |
| 403  | Forbidden: Authenticated but not admin       |
| 404  | Not Found                                    |

## Data types
- Decimal values (e.g., `total_amount`) are returned as strings with two decimals (e.g., `"1500.00"`).
- Dates: `yyyy-mm-dd`
- DateTime: ISO 8601 with timezone (e.g., `2025-10-06T09:00:00Z`)

## Pagination
- Page-number pagination with default page size 20
- Query param: `page`
- Paginated response wrapper: `{ count, next, previous, results }`

## Enums

| Field            | Allowed values                                  |
|------------------|--------------------------------------------------|
| payment_status   | `paid` · `pending` · `overdue`                   |
| payment_method   | `cash` · `bank_transfer` · `credit_card` · `online_payment` |
| status (computed)| `active` · `expired` · `pending` · `canceled`    |

---

## Resource schema: Rent

Writable fields (POST/PUT/PATCH)

| Field          | Type     | Required | Notes |
|----------------|----------|----------|-------|
| unit           | integer  | Yes      | Existing Unit ID |
| tenant         | integer  | Yes      | Existing Tenant ID |
| rent_start     | date     | Yes      | `YYYY-MM-DD`; must be <= `rent_end` |
| rent_end       | date     | Yes      | `YYYY-MM-DD`; must be >= `rent_start` |
| total_amount   | decimal  | Yes      | Send as string or number; returned as string |
| payment_status | string   | Yes      | One of payment_status enum |
| payment_method | string   | Yes      | One of payment_method enum |
| payment_date   | datetime | Yes      | ISO 8601 timestamp with timezone |
| notes          | string   | No       | Optional text (nullable) |
| attachment     | file     | No       | Use multipart/form-data to upload (nullable) |

Read-only fields (returned in responses)

| Field        | Type     | Description |
|--------------|----------|-------------|
| id           | integer  | Primary key |
| created_at   | datetime | Creation timestamp |
| status       | string   | Computed from payment_status and dates |
| unit_name    | string   | Unit name |
| unit_type    | string   | Unit type label (display) |
| tenant_name  | string   | Tenant full name |
| tenant_email | string   | Tenant email |
| tenant_phone | string   | Tenant phone |
| duration     | string   | Friendly span between start and end, e.g., `"12 days"`, `"1 month 6 days"` |
| cover_image  | string or null | First unit image URL if any |

Note: Do not send `status` in requests; it is computed by the server.

---

## Validation Rules
- Required: `unit`, `tenant`, `rent_start`, `rent_end`, `total_amount`, `payment_status`, `payment_method`, `payment_date`.
- Date order: `rent_end` must be on or after `rent_start`.
- Choice validation:
  - `payment_status` in {`paid`, `pending`, `overdue`}.
  - `payment_method` in {`cash`, `bank_transfer`, `credit_card`, `online_payment`}.
- Foreign keys must exist: `unit` and `tenant`.
- Overlap validation (enforced on create and when overlap-related fields change):
  - A unit cannot have two rents that overlap in dates.
  - A tenant cannot have overlapping rents across different units.
  - On updates, overlap checks run only if any of `unit`, `tenant`, `rent_start`, `rent_end` changes. Editing other fields (amount, notes, payment fields) does not trigger overlap errors.
- Attachments: Use `multipart/form-data` when sending a file; otherwise use JSON.

---

## Status computation
Status is computed on save from `payment_status` and the relation of today to `rent_end`:

| payment_status | Date relation (today vs rent_end) | Resulting status |
|----------------|-----------------------------------|------------------|
| paid           | today <= rent_end                 | active           |
| paid           | today > rent_end                  | expired          |
| pending        | any                               | pending          |
| overdue        | rent_end < today                  | expired          |
| overdue        | rent_end >= today                 | pending          |
| canceled       | (set internally)                  | stays canceled   |

Notes
- Clients should not send `status`; it’s computed on save. An internal `canceled` value, if set, is preserved by the system.

---

## Endpoints Summary

| Method | Path          | Description               |
|--------|---------------|---------------------------|
| GET    | /rents/       | List rents                |
| POST   | /rents/       | Create a rent             |
| GET    | /rents/{id}/  | Retrieve a rent by ID     |
| PUT    | /rents/{id}/  | Replace a rent (full)     |
| PATCH  | /rents/{id}/  | Update fields of a rent   |
| DELETE | /rents/{id}/  | Delete a rent             |

Filtering
- Query params on list: `unit`, `tenant`, and aliases `unit_id`, `tenant_id` (AND semantics when both provided).
- Pagination param: `page`.

---

## 1) List Rents
`GET /rents/`

Query params

| Name     | Type    | Notes                                |
|----------|---------|--------------------------------------|
| unit     | integer | Filter by Unit ID                    |
| tenant   | integer | Filter by Tenant ID                  |
| unit_id  | integer | Alias for `unit`                     |
| tenant_id| integer | Alias for `tenant`                   |
| page     | integer | 1-based page index                   |

Response 200
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 42,
      "unit": 7,
      "tenant": 3,
      "rent_start": "2025-10-05",
      "rent_end": "2025-11-10",
      "total_amount": "1500.00",
      "payment_status": "pending",
      "payment_method": "cash",
      "payment_date": "2025-10-05T12:34:56Z",
      "status": "pending",
      "notes": "First-time renter",
      "attachment": null,
      "created_at": "2025-10-05T12:34:56Z",
      "unit_name": "Unit A-101",
      "unit_type": "Apartment",
      "tenant_name": "John Doe",
      "tenant_email": "john@example.com",
      "tenant_phone": "+1234567890",
      "duration": "36 days",
      "cover_image": "https://example.com/unit-a101.jpg"
    }
  ]
}
```

Errors
- 401 Unauthorized / 403 Forbidden

---

## 2) Retrieve Rent
`GET /rents/{id}/`

Response 200
- Same shape as a list item.

Errors
- 401 Unauthorized / 403 Forbidden
- 404 Not Found

---

## 3) Create Rent
`POST /rents/`

Content types
- JSON: `application/json`
- With file: `multipart/form-data`

Request body (JSON)
```json
{
  "unit": 7,
  "tenant": 3,
  "rent_start": "2025-10-05",
  "rent_end": "2025-11-10",
  "total_amount": "1500.00",
  "payment_status": "pending",
  "payment_method": "cash",
  "payment_date": "2025-10-05T12:34:56Z",
  "notes": "First-time renter"
}
```

Response 201
```json
{
  "id": 43,
  "unit": 7,
  "tenant": 3,
  "rent_start": "2025-10-05",
  "rent_end": "2025-11-10",
  "total_amount": "1500.00",
  "payment_status": "pending",
  "payment_method": "cash",
  "payment_date": "2025-10-05T12:34:56Z",
  "status": "pending",
  "notes": "First-time renter",
  "attachment": null,
  "created_at": "2025-10-05T12:34:56Z",
  "unit_name": "Unit A-101",
  "unit_type": "Apartment",
  "tenant_name": "John Doe",
  "tenant_email": "john@example.com",
  "tenant_phone": "+1234567890",
  "duration": "36 days",
  "cover_image": "https://example.com/unit-a101.jpg"
}
```

Validation errors (400)
```json
{
  "payment_status": ["This field is required."],
  "payment_method": ["This field is required."],
  "payment_date": ["This field is required."]
}
```
Other examples (400)
```json
{ "payment_status": ["\"done\" is not a valid choice."] }
```
```json
{ "rent_end": ["Rent end date cannot be earlier than rent start date."] }
```
```json
{ "unit": ["Invalid pk \"9999\" - object does not exist."] }
```
```json
{ "unit": ["This unit already has a rent overlapping with the selected dates."] }
```
```json
{ "tenant": ["This tenant already has another rent overlapping with the selected dates."] }
```

Auth/permission errors
```json
{ "detail": "Authentication credentials were not provided." }
```
```json
{ "detail": "You do not have permission to perform this action." }
```

---

## 4) Update Rent
`PUT/PATCH /rents/{id}/`

Partial update example (PATCH)
```json
{
  "payment_status": "paid",
  "payment_method": "bank_transfer",
  "payment_date": "2025-10-06T09:00:00Z",
  "notes": "Payment received via bank."
}
```

Response 200
```json
{
  "id": 43,
  "unit": 7,
  "tenant": 3,
  "rent_start": "2025-10-05",
  "rent_end": "2025-11-10",
  "total_amount": "1500.00",
  "payment_status": "paid",
  "payment_method": "bank_transfer",
  "payment_date": "2025-10-06T09:00:00Z",
  "status": "active",
  "notes": "Payment received via bank.",
  "attachment": null,
  "created_at": "2025-10-05T12:34:56Z",
  "unit_name": "Unit A-101",
  "unit_type": "Apartment",
  "tenant_name": "John Doe",
  "tenant_email": "john@example.com",
  "tenant_phone": "+1234567890",
  "duration": "36 days",
  "cover_image": "https://example.com/unit-a101.jpg"
}
```

Errors
- 400 Bad Request (invalid choices, invalid date order, invalid foreign keys, overlaps)
- 401/403 Auth/permission errors
- 404 Not Found

---

## 5) Delete Rent
`DELETE /rents/{id}/`

Response
- 204 No Content (empty body)

Errors
- 401/403 Auth/permission errors
- 404 Not Found

---
#### **all rights back to bassanthossamxx**
