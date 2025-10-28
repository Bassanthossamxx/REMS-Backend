# Units API Documentation

## Overview
This document provides a detailed reference for the Units API, including endpoints, request/response formats, and filtering options. It also includes details about related entities such as `City` and `District`.

---

## Endpoints

### 1. List Units
**GET** `/api/units/`

Retrieve a paginated list of units.

#### Filters
- `type`: Filter by unit type (e.g., `apartment`, `villa`).
- `city`: Filter by city ID.
- `district`: Filter by district ID.
- `status`: Filter by unit status (`available`, `occupied`, `in_maintenance`).
- `from_date`: Show units available from a specific date.
- `to_date`: Show units available up to a specific date.
- `lease_from`: Filter units with lease start date greater than or equal to the specified date.
- `lease_to`: Filter units with lease end date less than or equal to the specified date.

#### Ordering
- `ordering=name`: Order by unit name.
- `ordering=-price_per_day`: Order by price per day in descending order.

#### Response
```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Unit A",
      "location_text": "Downtown",
      "city_name": "Cairo",
      "district_name": "Nasr City",
      "current_tenant_name": null,
      "price_per_day": "100.00",
      "type": "apartment",
      "status": "available",
      "lease_start": "2025-01-01",
      "lease_end": "2025-12-31",
      "cover_image": "https://example.com/media/units/unit-a.jpg"
    }
  ]
}
```

---

### 2. Retrieve Unit
**GET** `/api/units/{id}/`

Retrieve details of a specific unit.

#### Response
```json
{
  "id": 1,
  "name": "Unit A",
  "owner": 1,
  "city": 1,
  "district": 1,
  "location_url": "https://maps.google.com/...",
  "location_text": "Downtown",
  "status": "available",
  "type": "apartment",
  "bedrooms": 2,
  "bathrooms": 1,
  "area": 100,
  "price_per_day": "100.00",
  "owner_percentage": "30.00",
  "lease_start": "2025-01-01",
  "lease_end": "2025-12-31",
  "images": [
    "https://example.com/media/units/image1.jpg",
    "https://example.com/media/units/image2.jpg"
  ],
  "details": {
    "type": "apartment",
    "bedrooms": 2,
    "bathrooms": 1,
    "area": 100
  },
  "payments_summary": {
    "total_occasional_payment": "200.00",
    "total_occasional_payment_last_month": "50.00",
    "last_month_payments": []
  }
}
```

---

### 3. Create Unit
**POST** `/api/units/`

Create a new unit. This endpoint allows you to add a new unit to the system, including its details, location, and associated images.

#### Request Body
The request body should be in JSON format and include the following fields:

- `name` (string, required): The name of the unit. Must be unique.
- `owner` (integer, required): The ID of the owner associated with the unit.
- `city` (integer, required): The ID of the city where the unit is located.
- `district` (integer, required): The ID of the district where the unit is located.
- `location_url` (string, required): A valid URL pointing to the unit's location on a map.
- `location_text` (string, required): A textual description of the unit's location.
- `status` (string, optional): The current status of the unit. Defaults to `available`. Valid values are:
  - `available`
  - `occupied`
  - `in_maintenance`
- `type` (string, required): The type of the unit (e.g., `apartment`, `villa`).
- `bedrooms` (integer, required): The number of bedrooms in the unit.
- `bathrooms` (integer, required): The number of bathrooms in the unit.
- `area` (integer, required): The area of the unit in square meters.
- `price_per_day` (decimal, required): The daily rental price of the unit.
- `owner_percentage` (decimal, required): The percentage of revenue allocated to the owner.
- `lease_start` (date, required): The start date of the lease agreement.
- `lease_end` (date, required): The end date of the lease agreement.
- `images` (array of files, optional): A list of image files to be associated with the unit.

#### Status Options
The `status` field represents the current state of the unit. The available options are:
- `available`: The unit is available for rent.
- `occupied`: The unit is currently rented.
- `in_maintenance`: The unit is under maintenance.

#### Type Options
The `type` field represents the type of the unit. The available options are:
- `apartment`: A residential apartment.
- `villa`: A standalone villa.
- `studio`: A small studio apartment.
- `penthouse`: A luxury apartment on the top floor.
- `townhouse`: A multi-floor house attached to other similar units.

#### Example Request
```json
{
  "name": "Unit A",
  "owner": 1,
  "city": 1,
  "district": 1,
  "location_url": "https://maps.google.com/...",
  "location_text": "Downtown",
  "status": "available",
  "type": "apartment",
  "bedrooms": 2,
  "bathrooms": 1,
  "area": 100,
  "price_per_day": "100.00",
  "owner_percentage": "30.00",
  "lease_start": "2025-01-01",
  "lease_end": "2025-12-31",
  "images": ["image1.jpg", "image2.jpg"]
}
```

#### Validation Rules
- `name`: Must be unique and not exceed 100 characters.
- `owner_percentage`: Must be a decimal between 0.00 and 100.00.
- `lease_end`: Must be a date after `lease_start`.
- `images`: Each file must be a valid image format (e.g., JPEG, PNG).

#### Response
On success, the server returns the following response:

```json
{
  "id": 1,
  "name": "Unit A",
  "owner": 1,
  "city": 1,
  "district": 1,
  "location_url": "https://maps.google.com/...",
  "location_text": "Downtown",
  "status": "available",
  "type": "apartment",
  "bedrooms": 2,
  "bathrooms": 1,
  "area": 100,
  "price_per_day": "100.00",
  "owner_percentage": "30.00",
  "lease_start": "2025-01-01",
  "lease_end": "2025-12-31",
  "images": [
    "https://example.com/media/units/image1.jpg",
    "https://example.com/media/units/image2.jpg"
  ]
}
```

#### Error Responses
- `400 Bad Request`: Returned if the request body is invalid or required fields are missing.
  ```json
  {
    "error": "Validation error",
    "details": {
      "name": ["This field is required."],
      "owner_percentage": ["Ensure this value is less than or equal to 100."]
    }
  }
  ```
- `404 Not Found`: Returned if the specified `owner`, `city`, or `district` does not exist.

---

### 4. Update Unit
**PUT/PATCH** `/api/units/{id}/`

Update details of an existing unit.

#### Request
```json
{
  "name": "Updated Unit A",
  "price_per_day": "120.00"
}
```

#### Response
```json
{
  "id": 1,
  "name": "Updated Unit A",
  "price_per_day": "120.00"
}
```

---

### 5. Delete Unit
**DELETE** `/api/units/{id}/`

Delete a unit.

#### Response
`204 No Content`

---

## Related Entities

### City

#### Fields
- `id`: Unique identifier for the city.
- `name`: Name of the city.
- `created_at`: Timestamp when the city was created.
- `updated_at`: Timestamp when the city was last updated.
- `districts`: List of district names associated with the city.

#### Example Response
```json
{
  "id": 1,
  "name": "Cairo",
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-10-01T00:00:00Z",
  "districts": ["Nasr City", "Heliopolis"]
}
```

### District

#### Fields
- `id`: Unique identifier for the district.
- `name`: Name of the district.
- `city`: ID of the associated city.
- `city_name`: Name of the associated city.
- `created_at`: Timestamp when the district was created.
- `updated_at`: Timestamp when the district was last updated.

#### Example Response
```json
{
  "id": 1,
  "name": "Nasr City",
  "city": 1,
  "city_name": "Cairo",
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-10-01T00:00:00Z"
}
```

---

## Notes
- `lease_start` and `lease_end` represent the lease period between the owner and the company.
- Images are uploaded as files and returned as URLs in responses. Images are stored using Django's `ImageField` and served via `MEDIA_URL` (e.g., `/media/units/<filename>.jpg`). When using a remote storage/CDN (e.g., ImageKit), configure Django's DEFAULT_FILE_STORAGE; the response still includes a URL string.
- Use filters to find available units within a specific date range.
- The `payments_summary` field provides a summary of occasional payments for the unit.