# Amanat Database Entities - Python SQLAlchemy Implementation

This document contains Python (SQLAlchemy) equivalents of all JPA entities from the Amanat charity platform.

## Base Configuration

```python
from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum
from typing import Optional, List

from sqlalchemy import String, Text, Integer, BigInteger, Boolean, DECIMAL, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


class BaseEntity(Base):
    """Base entity with common fields (id, created_at, updated_at)"""
    __abstract__ = True

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
```

---

## Enums

```python
# Common Enums
class Language(PyEnum):
    RU = "RU"
    EN = "EN"
    AR = "AR"


class AdminRole(PyEnum):
    SUPER_ADMIN = "SUPER_ADMIN"
    MODERATOR = "MODERATOR"
    SUPPORT = "SUPPORT"


class CampaignStatus(PyEnum):
    DRAFT = "DRAFT"
    UNDER_REVIEW = "UNDER_REVIEW"
    PUBLISHED = "PUBLISHED"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


class CampaignPriority(PyEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class VirtualAccountStatus(PyEnum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    CLOSED = "CLOSED"


class ReportStatus(PyEnum):
    DRAFT = "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    PUBLISHED = "PUBLISHED"
    REJECTED = "REJECTED"


class Country(PyEnum):
    KZ = "KZ"
    RU = "RU"
    TR = "TR"


class DonationStatus(PyEnum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"


class PaymentMethodType(PyEnum):
    CARD = "CARD"
    APPLE_PAY = "APPLE_PAY"
    GOOGLE_PAY = "GOOGLE_PAY"


class NotificationType(PyEnum):
    CAMPAIGN_APPROVED = "CAMPAIGN_APPROVED"
    CAMPAIGN_REJECTED = "CAMPAIGN_REJECTED"
    DONATION_RECEIVED = "DONATION_RECEIVED"
    CAMPAIGN_COMPLETED = "CAMPAIGN_COMPLETED"
    NEW_REPORT = "NEW_REPORT"
    COMMENT_REPLY = "COMMENT_REPLY"


class NotificationCampaignStatus(PyEnum):
    DRAFT = "DRAFT"
    SCHEDULED = "SCHEDULED"
    SENDING = "SENDING"
    SENT = "SENT"
    FAILED = "FAILED"


class NotificationCampaignScreen(PyEnum):
    HOME = "HOME"
    CAMPAIGN_DETAIL = "CAMPAIGN_DETAIL"
    PROFILE = "PROFILE"


class AuthProvider(PyEnum):
    GOOGLE = "GOOGLE"
    APPLE = "APPLE"
    EMAIL = "EMAIL"
```

---

## Users Module

### AppUser Entity

```python
class AppUser(BaseEntity):
    """Application user entity"""
    __tablename__ = "app_users"

    uuid: Mapped[Optional[str]] = mapped_column(String(36), unique=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), unique=True)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255))
    auth_provider: Mapped[Optional[AuthProvider]] = mapped_column(String(20))

    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500))
    language: Mapped[Optional[Language]] = mapped_column(String(2))

    total_donated: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))
    donations_count: Mapped[Optional[int]] = mapped_column(Integer)

    fcm_token: Mapped[Optional[str]] = mapped_column(String(500))
    is_active: Mapped[Optional[bool]] = mapped_column(Boolean)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
```

### AdminUser Entity

```python
class AdminUser(BaseEntity):
    """Admin user entity"""
    __tablename__ = "admin_users"

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[AdminRole] = mapped_column(String(20), nullable=False)

    is_active: Mapped[Optional[bool]] = mapped_column(Boolean)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
```

### OtpCode Entity

```python
class OtpCode(BaseEntity):
    """OTP code for email verification"""
    __tablename__ = "otp_codes"

    email: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(6), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    is_used: Mapped[bool] = mapped_column(Boolean, nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False)
```

---

## Campaigns Module

### Campaign Entity

```python
class Campaign(BaseEntity):
    """Campaign entity"""
    __tablename__ = "campaigns"

    uuid: Mapped[Optional[str]] = mapped_column(String(36), unique=True)
    created_by: Mapped[int] = mapped_column(BigInteger, nullable=False)
    slug: Mapped[Optional[str]] = mapped_column(String(500), unique=True)

    goal_amount: Mapped[Decimal] = mapped_column(DECIMAL(12, 2), nullable=False)
    raised_amount: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))
    donors_count: Mapped[Optional[int]] = mapped_column(Integer)

    # Verification documents
    passport_front_url: Mapped[str] = mapped_column(String(500), nullable=False)
    passport_back_url: Mapped[str] = mapped_column(String(500), nullable=False)
    selfie_with_passport_url: Mapped[str] = mapped_column(String(500), nullable=False)
    additional_docs_urls: Mapped[Optional[str]] = mapped_column(Text)

    # Media
    media_urls: Mapped[Optional[str]] = mapped_column(Text)
    document_urls: Mapped[Optional[str]] = mapped_column(Text)

    # Status and approval
    status: Mapped[Optional[CampaignStatus]] = mapped_column(String(20))
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text)
    approved_by: Mapped[Optional[int]] = mapped_column(BigInteger)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Display settings
    priority: Mapped[Optional[CampaignPriority]] = mapped_column(String(20))
    is_featured: Mapped[Optional[bool]] = mapped_column(Boolean)

    # Dates
    starts_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relationships
    translations: Mapped[List["CampaignTranslation"]] = relationship(back_populates="campaign", lazy="select")
```

### CampaignTranslation Entity

```python
class CampaignTranslation(Base):
    """Campaign translation entity"""
    __tablename__ = "campaign_translations"
    __table_args__ = (
        UniqueConstraint("campaign_id", "language", name="uq_campaign_translation"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    campaign_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("campaigns.id"))
    language: Mapped[Language] = mapped_column(String(2))

    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="translations", lazy="select")
```

### VirtualAccount Entity

```python
class VirtualAccount(BaseEntity):
    """Virtual account for campaign funds"""
    __tablename__ = "virtual_accounts"

    campaign_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    account_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)

    balance: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))
    total_received: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))
    total_spent: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))

    status: Mapped[Optional[VirtualAccountStatus]] = mapped_column(String(20))
```

### CampaignVerification Entity

```python
class CampaignVerification(BaseEntity):
    """Campaign verification documents"""
    __tablename__ = "campaign_verifications"

    campaign_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)

    passport_front_url: Mapped[str] = mapped_column(String(500), nullable=False)
    passport_back_url: Mapped[str] = mapped_column(String(500), nullable=False)
    selfie_with_passport_url: Mapped[str] = mapped_column(String(500), nullable=False)
    additional_docs_urls: Mapped[Optional[str]] = mapped_column(Text)

    verified: Mapped[Optional[bool]] = mapped_column(Boolean)
    verified_by: Mapped[Optional[int]] = mapped_column(BigInteger)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
```

### Banner Entity

```python
class Banner(BaseEntity):
    """Banner entity for promotional content"""
    __tablename__ = "banners"

    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    external_url: Mapped[Optional[str]] = mapped_column(String(500))
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    country: Mapped[Optional[Country]] = mapped_column(String(2))

    starts_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    ends_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    shows_count: Mapped[Optional[int]] = mapped_column(Integer)
    clicks_count: Mapped[Optional[int]] = mapped_column(Integer)

    is_active: Mapped[Optional[bool]] = mapped_column(Boolean)
    created_by: Mapped[int] = mapped_column(BigInteger, nullable=False)

    # Relationships
    translations: Mapped[List["BannerTranslation"]] = relationship(back_populates="banner", lazy="select")
```

### BannerTranslation Entity

```python
class BannerTranslation(Base):
    """Banner translation entity"""
    __tablename__ = "banner_translations"
    __table_args__ = (
        UniqueConstraint("banner_id", "language", name="uq_banner_translation"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    banner_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("banners.id"))
    language: Mapped[Language] = mapped_column(String(2))
    title: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    banner: Mapped["Banner"] = relationship(back_populates="translations", lazy="select")
```

### Report Entity

```python
class Report(BaseEntity):
    """Campaign report entity"""
    __tablename__ = "reports"

    campaign_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    media_urls: Mapped[Optional[str]] = mapped_column(Text)
    document_urls: Mapped[Optional[str]] = mapped_column(Text)

    status: Mapped[Optional[ReportStatus]] = mapped_column(String(20))
    created_by: Mapped[int] = mapped_column(BigInteger, nullable=False)
    approved_by: Mapped[Optional[int]] = mapped_column(BigInteger)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relationships
    translations: Mapped[List["ReportTranslation"]] = relationship(back_populates="report", lazy="select")
```

### ReportTranslation Entity

```python
class ReportTranslation(Base):
    """Report translation entity"""
    __tablename__ = "report_translations"
    __table_args__ = (
        UniqueConstraint("report_id", "language", name="uq_report_translation"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("reports.id"))
    language: Mapped[Language] = mapped_column(String(2))

    title: Mapped[Optional[str]] = mapped_column(String(500))
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Relationships
    report: Mapped["Report"] = relationship(back_populates="translations", lazy="select")
```

### Comment Entity

```python
class Comment(BaseEntity):
    """Comment entity"""
    __tablename__ = "comments"

    app_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    campaign_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(BigInteger)

    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_hidden: Mapped[Optional[bool]] = mapped_column(Boolean)
```

### ReferralLink Entity

```python
class ReferralLink(BaseEntity):
    """Referral link entity"""
    __tablename__ = "referral_links"

    app_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    campaign_id: Mapped[Optional[int]] = mapped_column(BigInteger)

    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)

    clicks_count: Mapped[Optional[int]] = mapped_column(Integer)
    donations_count: Mapped[Optional[int]] = mapped_column(Integer)
    total_raised: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))

    is_active: Mapped[Optional[bool]] = mapped_column(Boolean)
```

### UserCampaignView Entity

```python
class UserCampaignView(Base):
    """User campaign view tracking"""
    __tablename__ = "user_campaign_views"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    app_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    campaign_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    viewed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    donated: Mapped[Optional[bool]] = mapped_column(Boolean)
    reminder_sent: Mapped[Optional[bool]] = mapped_column(Boolean)
    reminder_notification_id: Mapped[Optional[int]] = mapped_column(BigInteger)
```

---

## Payments Module

### Donation Entity

```python
class Donation(BaseEntity):
    """Donation entity"""
    __tablename__ = "donations"

    uuid: Mapped[Optional[str]] = mapped_column(String(36), unique=True)
    app_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    campaign_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    virtual_account_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    payment_method_id: Mapped[Optional[int]] = mapped_column(BigInteger)

    amount: Mapped[Decimal] = mapped_column(DECIMAL(10, 2), nullable=False)
    currency_code: Mapped[Optional[str]] = mapped_column(String(3))
    status: Mapped[Optional[DonationStatus]] = mapped_column(String(20))

    # Payment gateway fields
    pg_order_id: Mapped[Optional[str]] = mapped_column(String(255))
    pg_payment_id: Mapped[Optional[str]] = mapped_column(String(255))

    # Balance tracking
    balance_before: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))
    balance_after: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(12, 2))

    is_anonymous: Mapped[Optional[bool]] = mapped_column(Boolean)
    referral_link_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
```

### PaymentMethod Entity

```python
class PaymentMethod(BaseEntity):
    """Payment method entity"""
    __tablename__ = "payment_methods"

    app_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    type: Mapped[PaymentMethodType] = mapped_column(String(20), nullable=False)
    provider: Mapped[Optional[str]] = mapped_column(String(50))

    # Card details
    card_last_four: Mapped[Optional[str]] = mapped_column(String(4))
    card_brand: Mapped[Optional[str]] = mapped_column(String(20))
    card_exp_month: Mapped[Optional[int]] = mapped_column(Integer)
    card_exp_year: Mapped[Optional[int]] = mapped_column(Integer)

    token: Mapped[Optional[str]] = mapped_column(String(500))
    is_default: Mapped[Optional[bool]] = mapped_column(Boolean)
    is_active: Mapped[Optional[bool]] = mapped_column(Boolean)
```

### Payout Entity

```python
class Payout(BaseEntity):
    """Payout entity"""
    __tablename__ = "payouts"

    uuid: Mapped[Optional[str]] = mapped_column(String(36), unique=True)
    virtual_account_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    campaign_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    amount: Mapped[Decimal] = mapped_column(DECIMAL(12, 2), nullable=False)
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    invoice_url: Mapped[Optional[str]] = mapped_column(String(500))
    notes: Mapped[Optional[str]] = mapped_column(Text)

    created_by: Mapped[int] = mapped_column(BigInteger, nullable=False)
```

---

## Notifications Module

### Notification Entity

```python
class Notification(BaseEntity):
    """Notification entity"""
    __tablename__ = "notifications"

    app_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    type: Mapped[NotificationType] = mapped_column(String(50), nullable=False)
    deeplink: Mapped[Optional[str]] = mapped_column(String(500))

    is_read: Mapped[Optional[bool]] = mapped_column(Boolean)
    is_pushed: Mapped[Optional[bool]] = mapped_column(Boolean)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relationships
    translations: Mapped[List["NotificationTranslation"]] = relationship(back_populates="notification", lazy="select")
```

### NotificationTranslation Entity

```python
class NotificationTranslation(Base):
    """Notification translation entity"""
    __tablename__ = "notification_translations"
    __table_args__ = (
        UniqueConstraint("notification_id", "language", name="uq_notification_translation"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    notification_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("notifications.id"))
    language: Mapped[Language] = mapped_column(String(2))

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[Optional[str]] = mapped_column(Text)

    # Relationships
    notification: Mapped["Notification"] = relationship(back_populates="translations", lazy="select")
```

### NotificationCampaign Entity

```python
class NotificationCampaign(BaseEntity):
    """Notification campaign entity for mass notifications"""
    __tablename__ = "notification_campaigns"

    target_countries: Mapped[str] = mapped_column(Text, nullable=False)
    screen: Mapped[NotificationCampaignScreen] = mapped_column(String(50), nullable=False)
    campaign_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    deeplink: Mapped[Optional[str]] = mapped_column(String(500))

    scheduled_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[Optional[NotificationCampaignStatus]] = mapped_column(String(20))

    recipients_count: Mapped[Optional[int]] = mapped_column(Integer)
    created_by: Mapped[int] = mapped_column(BigInteger, nullable=False)

    # Relationships
    translations: Mapped[List["NotificationCampaignTranslation"]] = relationship(
        back_populates="notification_campaign", lazy="select"
    )
```

### NotificationCampaignTranslation Entity

```python
class NotificationCampaignTranslation(Base):
    """Notification campaign translation entity"""
    __tablename__ = "notification_campaign_translations"
    __table_args__ = (
        UniqueConstraint("notification_campaign_id", "language", name="uq_notification_campaign_translation"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    notification_campaign_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("notification_campaigns.id"))
    language: Mapped[Language] = mapped_column(String(2))

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[Optional[str]] = mapped_column(Text)

    # Relationships
    notification_campaign: Mapped["NotificationCampaign"] = relationship(
        back_populates="translations", lazy="select"
    )
```

---

## Database Session Configuration

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Database URL example
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/amanat_db"

# Create engine
engine = create_engine(DATABASE_URL, echo=True)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables
def init_db():
    Base.metadata.create_all(bind=engine)

# Dependency for getting DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

## Usage Example

```python
from sqlalchemy.orm import Session

def create_campaign(db: Session):
    """Example: Create a campaign with translations"""

    campaign = Campaign(
        created_by=1,
        goal_amount=Decimal("100000.00"),
        passport_front_url="https://example.com/passport_front.jpg",
        passport_back_url="https://example.com/passport_back.jpg",
        selfie_with_passport_url="https://example.com/selfie.jpg",
        status=CampaignStatus.DRAFT
    )

    # Add translations
    campaign.translations = [
        CampaignTranslation(
            language=Language.RU,
            title="Помощь детям",
            description="Описание кампании"
        ),
        CampaignTranslation(
            language=Language.EN,
            title="Help for children",
            description="Campaign description"
        )
    ]

    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    return campaign


def get_campaign_with_translations(db: Session, campaign_id: int):
    """Example: Query campaign with translations"""
    from sqlalchemy.orm import selectinload
    from sqlalchemy import select

    stmt = select(Campaign).where(Campaign.id == campaign_id).options(
        selectinload(Campaign.translations)
    )

    result = db.execute(stmt)
    campaign = result.scalar_one_or_none()

    return campaign
```

---

## Notes

1. **Decimal Type**: Use `Decimal` from Python's `decimal` module for monetary values
2. **DateTime**: Use `datetime` from Python's `datetime` module
3. **Enums**: All enums are implemented as Python `Enum` classes with string values
4. **Relationships**: Lazy loading is set to `"select"` (equivalent to JPA's `LAZY`)
5. **Unique Constraints**: Translation tables have composite unique constraints on `(entity_id, language)`
6. **BigInteger**: Corresponds to Java's `Long` type
7. **Text**: For large text fields (equivalent to `columnDefinition = "TEXT"`)

---

Generated from Amanat project JPA entities