# ALX Travel App 0x02 – Chapa Payment Integration

## Setup
1. Duplicate from `alx_travel_app_0x01`
2. Add Chapa secret key to `.env`:


## Endpoints
- `POST /api/payments/initiate/<booking_id>/` → Initiates payment, returns checkout link.
- `GET /api/payments/verify/<tx_ref>/` → Verifies payment status.

## Testing
Use Chapa sandbox credentials:
- Docs: [https://developer.chapa.co/](https://developer.chapa.co/)

Workflow:
1. Create a booking.
2. Call `initiate` to get checkout URL.
3. Complete payment in Chapa sandbox.
4. Call `verify` to confirm and update status in DB.
