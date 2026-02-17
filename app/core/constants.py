"""Application constants - single source of truth for statuses and magic strings."""

# Booking statuses
class BookingStatus:
    PENDING_PAYMENT = "pending_payment"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class AssignmentStatus:
    PENDING = "pending_assignment"
    ASSIGNED = "assigned"


# Payment statuses
class PaymentStatus:
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


# Refund types
class RefundType:
    FULL = "full"
    PARTIAL = "partial"


# Error codes (for consistent API responses)
class ErrorCode:
    SLOT_ALREADY_BOOKED = "SLOT_ALREADY_BOOKED"
    BOOKING_NOT_FOUND = "Booking not found"
    ALREADY_CANCELLED = "Already cancelled"
    INVALID_PARTNER_OR_CUSTOMER = "Invalid partner_id or customer_id"


# Payment state machine - valid transitions
PAYMENT_TRANSITIONS = {
    PaymentStatus.PENDING: [PaymentStatus.COMPLETED, PaymentStatus.FAILED],
    PaymentStatus.COMPLETED: [],
    PaymentStatus.FAILED: [PaymentStatus.PENDING],
    PaymentStatus.REFUNDED: [],
    PaymentStatus.PARTIALLY_REFUNDED: [PaymentStatus.REFUNDED],
}

# Hours threshold for partial vs full refund
REFUND_PARTIAL_HOURS_THRESHOLD = 24
REFUND_PARTIAL_MULTIPLIER = 0.5
