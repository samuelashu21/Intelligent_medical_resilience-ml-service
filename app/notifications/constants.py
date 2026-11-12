class NotificationChannel:
    IN_APP = "IN_APP"
    EMAIL = "EMAIL"
    SMS = "SMS"

    CHOICES = [
        (IN_APP, "In-app"),
        (EMAIL, "Email"),
        (SMS, "SMS"),
    ]


class NotificationPriority:
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

    CHOICES = [
        (LOW, "Low"),
        (NORMAL, "Normal"),
        (HIGH, "High"),
        (CRITICAL, "Critical"),
    ]


class NotificationStatus:
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SENT = "SENT"
    PARTIALLY_SENT = "PARTIALLY_SENT"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

    CHOICES = [
        (PENDING, "Pending"),
        (PROCESSING, "Processing"),
        (SENT, "Sent"),
        (PARTIALLY_SENT, "Partially sent"),
        (FAILED, "Failed"),
        (CANCELLED, "Cancelled"),
    ]


class DeliveryStatus:
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SENT = "SENT"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"

    CHOICES = [
        (PENDING, "Pending"),
        (PROCESSING, "Processing"),
        (SENT, "Sent"),
        (FAILED, "Failed"),
        (SKIPPED, "Skipped"),
    ]


class NotificationEvent:
    SYSTEM = "SYSTEM"
    LOW_STOCK = "LOW_STOCK"
    STOCKOUT_RISK = "STOCKOUT_RISK"
    STOCKOUT = "STOCKOUT"
    EXPIRY_WARNING = "EXPIRY_WARNING"
    REDISTRIBUTION_REQUEST = "REDISTRIBUTION_REQUEST"
    REDISTRIBUTION_APPROVED = "REDISTRIBUTION_APPROVED"
    REDISTRIBUTION_REJECTED = "REDISTRIBUTION_REJECTED"
    DELIVERY_UPDATE = "DELIVERY_UPDATE"
    PROCUREMENT_UPDATE = "PROCUREMENT_UPDATE"

    CHOICES = [
        (SYSTEM, "System"),
        (LOW_STOCK, "Low stock"),
        (STOCKOUT_RISK, "Stockout risk"),
        (STOCKOUT, "Stockout"),
        (EXPIRY_WARNING, "Expiry warning"),
        (REDISTRIBUTION_REQUEST, "Redistribution request"),
        (REDISTRIBUTION_APPROVED, "Redistribution approved"),
        (REDISTRIBUTION_REJECTED, "Redistribution rejected"),
        (DELIVERY_UPDATE, "Delivery update"),
        (PROCUREMENT_UPDATE, "Procurement update"),
    ]