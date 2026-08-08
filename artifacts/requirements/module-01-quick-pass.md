# SkillSwap - Module 01 Quick Pass Requirements

## 1. Explicit Requirements (5 Initial Core Items)
1. **Provider Discovery:** Users can browse provider profiles by category with ratings.
2. **Booking & Payment:** Users can book time slots and pay through the platform.
3. **Provider Dashboard:** Providers can set availability, pricing, and service descriptions, and view upcoming bookings and earnings.
4. **Platform Commission:** The platform deducts a 15% commission on provider earnings.
5. **Provider Vetting:** Admin approval is required for vetting new service providers before listing.

## 2. Key Ambiguities
1. **Cancellation Refund Rules:** The spec states "cancellation policy applied", but does not specify structured refund percentage tiers, timing windows, or automated vs manual refund processing.
2. **City Expansion Data Boundary:** The spec mentions scaling from 1 city to 5 cities within 6 months, but does not define whether cities have isolated timezones, multi-currency support, or distinct category taxonomies.

## 3. Top Priority PM Question
> *"When a booking is canceled by a user within 24 hours of the time slot, how is the 15% platform commission handled between the user refund and provider payout?"*
