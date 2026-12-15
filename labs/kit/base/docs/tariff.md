# Tariff decision 2026-03

The unit approved these rules in March 2026. `src/booking/pricing.py` implements them.

| Rule | Value |
|---|---|
| Base | the hourly rate of the venue, charged by the half hour |
| Weekend surcharge | 25% of the base on Friday and Saturday |
| Peak surcharge | 20% of the hire that falls between 17:00 and 22:00 |
| Charity discount | 50% of the hire with its surcharges |
| Government bodies | pay no hire |
| Cleaning fee | SAR 150 for more than 100 attendees in a hall or the exhibition space; no discount applies to it |
| VAT | 15% of everything above |
| Deposit | 20% of the total, at least SAR 100, never more than the total |

Amounts are rounded half up to the halala at each percentage.

## Cancellation

| Notice before the start | Refund of the deposit |
|---|---|
| 72 hours or more | all of it |
| 24 hours or more | half of it |
| less than 24 hours | none |

Government bodies always receive the deposit back. A booking that was never confirmed
paid no deposit and refunds nothing.
