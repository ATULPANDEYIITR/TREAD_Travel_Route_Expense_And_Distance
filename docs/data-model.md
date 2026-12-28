# Journey data dictionary

| Field | Type | Rule | Description |
|---|---|---|---|
| `id` | UUID string | System generated | Stable journey identifier. |
| `origin`, `destination` | Text | Required, 1-120 characters, distinct ignoring case | User-supplied place labels. |
| `distance_km` | Decimal | Finite and greater than zero | Recorded distance for this journey. |
| `trip_date` | ISO date | `YYYY-MM-DD` | Date the journey occurred. |
| `mode` | Text | Required, up to 40 characters | Transport mode, normalized to lowercase. |
| `currency` | Code | Three uppercase letters | Currency of all amounts on the journey. |
| `fare_amount` | Decimal | Non-negative, at most 2 decimals | Ticket or fare expense. |
| `toll_amount` | Decimal | Non-negative, at most 2 decimals | Toll expense. |
| `parking_amount` | Decimal | Non-negative, at most 2 decimals | Parking expense. |
| `transfer_amount` | Decimal | Non-negative, at most 2 decimals | Connection or transfer expense. |
| `fuel_amount` | Decimal | Non-negative, at most 2 decimals | Fuel expense assigned to this journey. |
| `other_amount` | Decimal | Non-negative, at most 2 decimals | Other direct journey expense. |
| `passengers` | Integer | At least 1 | Number of travellers represented by the record. |
| `duration_minutes` | Integer or null | Non-negative | Optional observed or estimated duration. |
| `notes` | Text | At most 2,000 characters | Optional user notes. Avoid sensitive data. |
| `created_at` | ISO timestamp | System generated | Record creation timestamp in UTC. |

`total_cost` and `cost_per_km` are derived values and are not stored as independent mutable fields. TREAD groups financial analytics by currency; it does not perform exchange-rate conversion. Distance is summed independently of currency.
