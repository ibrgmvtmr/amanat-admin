from django.db import models


class UnmanagedModel(models.Model):
    class Meta:
        abstract = True
        managed = False


class BaseEntity(UnmanagedModel):
    id = models.BigAutoField(primary_key=True, verbose_name="ID")
    created_at = models.DateTimeField(verbose_name="Дата создания")
    updated_at = models.DateTimeField(verbose_name="Дата обновления")

    class Meta(UnmanagedModel.Meta):
        abstract = True


class Language(models.TextChoices):
    RU = "RU", "RU"
    EN = "EN", "EN"
    AR = "AR", "AR"


class AdminRole(models.TextChoices):
    SUPER_ADMIN = "SUPER_ADMIN", "SUPER_ADMIN"
    MODERATOR = "MODERATOR", "MODERATOR"
    SUPPORT = "SUPPORT", "SUPPORT"


class CampaignStatus(models.TextChoices):
    DRAFT = "DRAFT", "DRAFT"
    UNDER_REVIEW = "UNDER_REVIEW", "UNDER_REVIEW"
    PUBLISHED = "PUBLISHED", "PUBLISHED"
    PAUSED = "PAUSED", "PAUSED"
    COMPLETED = "COMPLETED", "COMPLETED"
    REJECTED = "REJECTED", "REJECTED"
    CANCELLED = "CANCELLED", "CANCELLED"


class CampaignPriority(models.TextChoices):
    LOW = "LOW", "LOW"
    MEDIUM = "MEDIUM", "MEDIUM"
    HIGH = "HIGH", "HIGH"
    URGENT = "URGENT", "URGENT"


class VirtualAccountStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "ACTIVE"
    SUSPENDED = "SUSPENDED", "SUSPENDED"
    CLOSED = "CLOSED", "CLOSED"


class ReportStatus(models.TextChoices):
    DRAFT = "DRAFT", "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL", "PENDING_APPROVAL"
    PUBLISHED = "PUBLISHED", "PUBLISHED"
    REJECTED = "REJECTED", "REJECTED"


class Country(models.TextChoices):
    KZ = "KZ", "KZ"
    RU = "RU", "RU"
    TR = "TR", "TR"


class DonationStatus(models.TextChoices):
    PENDING = "PENDING", "PENDING"
    COMPLETED = "COMPLETED", "COMPLETED"
    FAILED = "FAILED", "FAILED"
    REFUNDED = "REFUNDED", "REFUNDED"


class PaymentMethodType(models.TextChoices):
    CARD = "CARD", "CARD"
    APPLE_PAY = "APPLE_PAY", "APPLE_PAY"
    GOOGLE_PAY = "GOOGLE_PAY", "GOOGLE_PAY"


class NotificationType(models.TextChoices):
    CAMPAIGN_APPROVED = "CAMPAIGN_APPROVED", "CAMPAIGN_APPROVED"
    CAMPAIGN_REJECTED = "CAMPAIGN_REJECTED", "CAMPAIGN_REJECTED"
    DONATION_RECEIVED = "DONATION_RECEIVED", "DONATION_RECEIVED"
    CAMPAIGN_COMPLETED = "CAMPAIGN_COMPLETED", "CAMPAIGN_COMPLETED"
    NEW_REPORT = "NEW_REPORT", "NEW_REPORT"
    COMMENT_REPLY = "COMMENT_REPLY", "COMMENT_REPLY"


class NotificationCampaignStatus(models.TextChoices):
    DRAFT = "DRAFT", "DRAFT"
    SCHEDULED = "SCHEDULED", "SCHEDULED"
    SENDING = "SENDING", "SENDING"
    SENT = "SENT", "SENT"
    FAILED = "FAILED", "FAILED"


class NotificationCampaignScreen(models.TextChoices):
    HOME = "HOME", "HOME"
    CAMPAIGN_DETAIL = "CAMPAIGN_DETAIL", "CAMPAIGN_DETAIL"
    PROFILE = "PROFILE", "PROFILE"


class AuthProvider(models.TextChoices):
    GOOGLE = "GOOGLE", "GOOGLE"
    APPLE = "APPLE", "APPLE"
    EMAIL = "EMAIL", "EMAIL"


class AppUser(BaseEntity):
    uuid = models.CharField("UUID", max_length=36, unique=True, null=True, blank=True)
    email = models.EmailField("Email", max_length=255, unique=True, null=True, blank=True)
    phone = models.CharField("Телефон", max_length=20, unique=True, null=True, blank=True)
    password_hash = models.CharField("Хеш пароля", max_length=255, null=True, blank=True)
    auth_provider = models.CharField(
        "Провайдер авторизации", max_length=20, choices=AuthProvider.choices, null=True, blank=True
    )
    first_name = models.CharField("Имя", max_length=100, null=True, blank=True)
    last_name = models.CharField("Фамилия", max_length=100, null=True, blank=True)
    avatar_url = models.CharField("Ссылка на аватар", max_length=500, null=True, blank=True)
    language = models.CharField("Язык", max_length=2, choices=Language.choices, null=True, blank=True)
    total_donated = models.DecimalField(
        "Сумма пожертвований", max_digits=12, decimal_places=2, null=True, blank=True
    )
    donations_count = models.IntegerField("Количество пожертвований", null=True, blank=True)
    fcm_token = models.CharField("FCM токен", max_length=500, null=True, blank=True)
    is_active = models.BooleanField("Активен", null=True, blank=True)
    last_login_at = models.DateTimeField("Последний вход", null=True, blank=True)

    def __str__(self):
        full_name = f"{(self.first_name or '').strip()} {(self.last_name or '').strip()}".strip()
        return full_name or self.email or self.phone or f"Пользователь #{self.id}"

    class Meta(BaseEntity.Meta):
        db_table = "app_users"
        verbose_name = "Пользователь приложения"
        verbose_name_plural = "Пользователи приложения"


class AdminUser(BaseEntity):
    email = models.EmailField("Email", max_length=255, unique=True)
    password_hash = models.CharField("Хеш пароля", max_length=255)
    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    role = models.CharField("Роль", max_length=20, choices=AdminRole.choices)
    is_active = models.BooleanField("Активен", null=True, blank=True)
    last_login_at = models.DateTimeField("Последний вход", null=True, blank=True)

    def __str__(self):
        full_name = f"{self.first_name} {self.last_name}".strip()
        return f"{full_name} ({self.email})"

    class Meta(BaseEntity.Meta):
        db_table = "admin_users"
        verbose_name = "Администратор"
        verbose_name_plural = "Администраторы"


class OtpCode(BaseEntity):
    email = models.EmailField("Email", max_length=255)
    code = models.CharField("OTP код", max_length=6)
    expires_at = models.DateTimeField("Действует до")
    is_used = models.BooleanField("Использован")
    attempts = models.IntegerField("Количество попыток")

    def __str__(self):
        return f"OTP {self.code} для {self.email}"

    class Meta(BaseEntity.Meta):
        db_table = "otp_codes"
        verbose_name = "OTP код"
        verbose_name_plural = "OTP коды"


class Campaign(BaseEntity):
    uuid = models.CharField("UUID", max_length=36, unique=True, null=True, blank=True)
    created_by = models.BigIntegerField("Создано пользователем ID")
    slug = models.CharField("Слаг", max_length=500, unique=True, null=True, blank=True)
    goal_amount = models.DecimalField("Целевая сумма", max_digits=12, decimal_places=2)
    raised_amount = models.DecimalField("Собранная сумма", max_digits=12, decimal_places=2, null=True, blank=True)
    donors_count = models.IntegerField("Количество доноров", null=True, blank=True)
    passport_front_url = models.CharField("Фото паспорта (лицо)", max_length=500, null=True, blank=True)
    passport_back_url = models.CharField("Фото паспорта (оборот)", max_length=500, null=True, blank=True)
    selfie_with_passport_url = models.CharField("Селфи с паспортом", max_length=500, null=True, blank=True)
    additional_docs_urls = models.TextField("Дополнительные документы", null=True, blank=True)
    media_urls = models.TextField("Медиафайлы", null=True, blank=True)
    document_urls = models.TextField("Документы", null=True, blank=True)
    status = models.CharField("Статус", max_length=20, choices=CampaignStatus.choices, null=True, blank=True)
    rejection_reason = models.TextField("Причина отклонения", null=True, blank=True)
    approved_by = models.BigIntegerField("Одобрено пользователем ID", null=True, blank=True)
    approved_at = models.DateTimeField("Дата одобрения", null=True, blank=True)
    priority = models.CharField("Приоритет", max_length=20, choices=CampaignPriority.choices, null=True, blank=True)
    is_featured = models.BooleanField("Рекомендуемая", null=True, blank=True)
    starts_at = models.DateTimeField("Дата начала", null=True, blank=True)
    completed_at = models.DateTimeField("Дата завершения", null=True, blank=True)

    def __str__(self):
        return self.slug or self.uuid or f"Кампания #{self.id}"

    class Meta(BaseEntity.Meta):
        db_table = "campaigns"
        verbose_name = "Кампания"
        verbose_name_plural = "Кампании"


# class CampaignTranslation(UnmanagedModel):
#     id = models.BigAutoField(primary_key=True)
#     campaign = models.ForeignKey(
#         Campaign,
#         on_delete=models.DO_NOTHING,
#         db_column="campaign_id",
#         related_name="translations",
#     )
#     language = models.CharField(max_length=2, choices=Language.choices)
#     title = models.CharField(max_length=500)
#     description = models.TextField()

#     class Meta(UnmanagedModel.Meta):
#         db_table = "campaign_translations"
#         constraints = [
#             models.UniqueConstraint(
#                 fields=["campaign", "language"],
#                 name="uq_campaign_translation",
#             )
#         ]


class VirtualAccount(BaseEntity):
    campaign = models.OneToOneField(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        related_name="virtual_account",
        verbose_name="Кампания",
    )
    account_number = models.CharField("Номер счета", max_length=20, unique=True)
    balance = models.DecimalField("Баланс", max_digits=12, decimal_places=2, null=True, blank=True)
    total_received = models.DecimalField("Всего поступило", max_digits=12, decimal_places=2, null=True, blank=True)
    total_spent = models.DecimalField("Всего потрачено", max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField("Статус", max_length=20, choices=VirtualAccountStatus.choices, null=True, blank=True)

    def __str__(self):
        return f"Счет {self.account_number} (кампания #{self.campaign_id})"

    class Meta(BaseEntity.Meta):
        db_table = "virtual_accounts"
        verbose_name = "Виртуальный счет"
        verbose_name_plural = "Виртуальные счета"


# class CampaignVerification(BaseEntity):
#     campaign = models.OneToOneField(
#         Campaign,
#         on_delete=models.DO_NOTHING,
#         db_column="campaign_id",
#         related_name="verification",
#     )
#     passport_front_url = models.CharField(max_length=500)
#     passport_back_url = models.CharField(max_length=500)
#     selfie_with_passport_url = models.CharField(max_length=500)
#     additional_docs_urls = models.TextField(null=True, blank=True)
#     verified = models.BooleanField(null=True, blank=True)
#     verified_by = models.BigIntegerField(null=True, blank=True)
#     verified_at = models.DateTimeField(null=True, blank=True)

#     class Meta(BaseEntity.Meta):
#         db_table = "campaign_verifications"


class Banner(BaseEntity):
    image_url = models.CharField("Ссылка на изображение", max_length=500)
    external_url = models.CharField("Внешняя ссылка", max_length=500, null=True, blank=True)
    position = models.IntegerField("Позиция")
    country = models.CharField("Страна", max_length=2, choices=Country.choices, null=True, blank=True)
    starts_at = models.DateTimeField("Дата начала показа", null=True, blank=True)
    ends_at = models.DateTimeField("Дата окончания показа", null=True, blank=True)
    shows_count = models.IntegerField("Количество показов", null=True, blank=True)
    clicks_count = models.IntegerField("Количество кликов", null=True, blank=True)
    is_active = models.BooleanField("Активен", null=True, blank=True)
    created_by = models.BigIntegerField("Создано пользователем ID")

    def __str__(self):
        return f"Баннер #{self.id} (позиция {self.position})"

    class Meta(BaseEntity.Meta):
        db_table = "banners"
        verbose_name = "Баннер"
        verbose_name_plural = "Баннеры"


# class BannerTranslation(UnmanagedModel):
#     id = models.BigAutoField(primary_key=True)
#     banner = models.ForeignKey(
#         Banner,
#         on_delete=models.DO_NOTHING,
#         db_column="banner_id",
#         related_name="translations",
#     )
#     language = models.CharField(max_length=2, choices=Language.choices)
#     title = models.CharField(max_length=255)

#     class Meta(UnmanagedModel.Meta):
#         db_table = "banner_translations"
#         constraints = [
#             models.UniqueConstraint(
#                 fields=["banner", "language"],
#                 name="uq_banner_translation",
#             )
#         ]


class Report(BaseEntity):
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        related_name="reports",
        verbose_name="Кампания",
    )
    media_urls = models.TextField("Медиафайлы", null=True, blank=True)
    document_urls = models.TextField("Документы", null=True, blank=True)
    status = models.CharField("Статус", max_length=20, choices=ReportStatus.choices, null=True, blank=True)
    created_by = models.BigIntegerField("Создано пользователем ID")
    approved_by = models.BigIntegerField("Одобрено пользователем ID", null=True, blank=True)
    published_at = models.DateTimeField("Дата публикации", null=True, blank=True)

    def __str__(self):
        return f"Отчет #{self.id} по кампании #{self.campaign_id}"

    class Meta(BaseEntity.Meta):
        db_table = "reports"
        verbose_name = "Отчет"
        verbose_name_plural = "Отчеты"


class ReportTranslation(UnmanagedModel):
    id = models.BigAutoField(primary_key=True, verbose_name="ID")
    report = models.ForeignKey(
        Report,
        on_delete=models.DO_NOTHING,
        db_column="report_id",
        related_name="translations",
        verbose_name="Отчет",
    )
    language = models.CharField("Язык", max_length=2, choices=Language.choices)
    title = models.CharField("Заголовок", max_length=500, null=True, blank=True)
    description = models.TextField("Описание", null=True, blank=True)

    def __str__(self):
        return self.title or f"Перевод отчета #{self.report_id} ({self.language})"

    class Meta(UnmanagedModel.Meta):
        db_table = "report_translations"
        verbose_name = "Перевод отчета"
        verbose_name_plural = "Переводы отчетов"
        constraints = [
            models.UniqueConstraint(
                fields=["report", "language"],
                name="uq_report_translation",
            )
        ]


class Comment(BaseEntity):
    app_user = models.ForeignKey(
        AppUser,
        on_delete=models.DO_NOTHING,
        db_column="app_user_id",
        related_name="comments",
        verbose_name="Пользователь",
    )
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        related_name="comments",
        verbose_name="Кампания",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.DO_NOTHING,
        db_column="parent_id",
        null=True,
        blank=True,
        related_name="replies",
        verbose_name="Родительский комментарий",
    )
    content = models.TextField("Содержимое")
    is_hidden = models.BooleanField("Скрыт", null=True, blank=True)

    def __str__(self):
        short_content = (self.content or "").strip()
        if len(short_content) > 40:
            short_content = f"{short_content[:40]}..."
        return short_content or f"Комментарий #{self.id}"

    class Meta(BaseEntity.Meta):
        db_table = "comments"
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"


class ReferralLink(BaseEntity):
    app_user = models.ForeignKey(
        AppUser,
        on_delete=models.DO_NOTHING,
        db_column="app_user_id",
        related_name="referral_links",
        verbose_name="Пользователь",
    )
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        null=True,
        blank=True,
        related_name="referral_links",
        verbose_name="Кампания",
    )
    code = models.CharField("Код", max_length=20, unique=True)
    url = models.CharField("Ссылка", max_length=500)
    clicks_count = models.IntegerField("Количество кликов", null=True, blank=True)
    donations_count = models.IntegerField("Количество пожертвований", null=True, blank=True)
    total_raised = models.DecimalField("Сумма сборов", max_digits=12, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField("Активна", null=True, blank=True)

    def __str__(self):
        return f"{self.code} -> {self.url}"

    class Meta(BaseEntity.Meta):
        db_table = "referral_links"
        verbose_name = "Реферальная ссылка"
        verbose_name_plural = "Реферальные ссылки"


class UserCampaignView(UnmanagedModel):
    id = models.BigAutoField(primary_key=True, verbose_name="ID")
    app_user = models.ForeignKey(
        AppUser,
        on_delete=models.DO_NOTHING,
        db_column="app_user_id",
        related_name="campaign_views",
        verbose_name="Пользователь",
    )
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        related_name="user_views",
        verbose_name="Кампания",
    )
    viewed_at = models.DateTimeField("Дата просмотра")
    donated = models.BooleanField("Пожертвовал", null=True, blank=True)
    reminder_sent = models.BooleanField("Напоминание отправлено", null=True, blank=True)
    reminder_notification_id = models.BigIntegerField("ID уведомления-напоминания", null=True, blank=True)

    def __str__(self):
        return f"Просмотр: user #{self.app_user_id}, campaign #{self.campaign_id}"

    class Meta(UnmanagedModel.Meta):
        db_table = "user_campaign_views"
        verbose_name = "Просмотр кампании"
        verbose_name_plural = "Просмотры кампаний"


class PaymentMethod(BaseEntity):
    app_user = models.ForeignKey(
        AppUser,
        on_delete=models.DO_NOTHING,
        db_column="app_user_id",
        related_name="payment_methods",
        verbose_name="Пользователь",
    )
    type = models.CharField("Тип метода", max_length=20, choices=PaymentMethodType.choices)
    provider = models.CharField("Провайдер", max_length=50, null=True, blank=True)
    card_last_four = models.CharField("Последние 4 цифры карты", max_length=4, null=True, blank=True)
    card_brand = models.CharField("Платежная система", max_length=20, null=True, blank=True)
    card_exp_month = models.IntegerField("Месяц окончания карты", null=True, blank=True)
    card_exp_year = models.IntegerField("Год окончания карты", null=True, blank=True)
    token = models.CharField("Токен", max_length=500, null=True, blank=True)
    is_default = models.BooleanField("По умолчанию", null=True, blank=True)
    is_active = models.BooleanField("Активен", null=True, blank=True)

    def __str__(self):
        if self.card_last_four:
            return f"{self.type} ****{self.card_last_four}"
        return f"{self.type} (user #{self.app_user_id})"

    class Meta(BaseEntity.Meta):
        db_table = "payment_methods"
        verbose_name = "Способ оплаты"
        verbose_name_plural = "Способы оплаты"


class Donation(BaseEntity):
    uuid = models.CharField("UUID", max_length=36, unique=True, null=True, blank=True)
    app_user = models.ForeignKey(
        AppUser,
        on_delete=models.DO_NOTHING,
        db_column="app_user_id",
        related_name="donations",
        verbose_name="Пользователь",
    )
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        related_name="donations",
        verbose_name="Кампания",
    )
    virtual_account = models.ForeignKey(
        VirtualAccount,
        on_delete=models.DO_NOTHING,
        db_column="virtual_account_id",
        related_name="donations",
        verbose_name="Виртуальный счет",
    )
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.DO_NOTHING,
        db_column="payment_method_id",
        null=True,
        blank=True,
        related_name="donations",
        verbose_name="Способ оплаты",
    )
    amount = models.DecimalField("Сумма", max_digits=10, decimal_places=2)
    currency_code = models.CharField("Код валюты", max_length=3, null=True, blank=True)
    status = models.CharField("Статус", max_length=20, choices=DonationStatus.choices, null=True, blank=True)
    pg_order_id = models.CharField("ID заказа в платежной системе", max_length=255, null=True, blank=True)
    pg_payment_id = models.CharField("ID платежа в платежной системе", max_length=255, null=True, blank=True)
    balance_before = models.DecimalField("Баланс до", max_digits=12, decimal_places=2, null=True, blank=True)
    balance_after = models.DecimalField("Баланс после", max_digits=12, decimal_places=2, null=True, blank=True)
    is_anonymous = models.BooleanField("Анонимно", null=True, blank=True)
    referral_link_id = models.BigIntegerField("ID реферальной ссылки", null=True, blank=True)
    completed_at = models.DateTimeField("Дата завершения", null=True, blank=True)

    def __str__(self):
        return self.uuid or f"Пожертвование #{self.id} ({self.amount})"

    class Meta(BaseEntity.Meta):
        db_table = "donations"
        verbose_name = "Пожертвование"
        verbose_name_plural = "Пожертвования"


class Payout(BaseEntity):
    uuid = models.CharField("UUID", max_length=36, unique=True, null=True, blank=True)
    virtual_account = models.ForeignKey(
        VirtualAccount,
        on_delete=models.DO_NOTHING,
        db_column="virtual_account_id",
        related_name="payouts",
        verbose_name="Виртуальный счет",
    )
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        related_name="payouts",
        verbose_name="Кампания",
    )
    amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2)
    purpose = models.TextField("Назначение")
    invoice_url = models.CharField("Ссылка на счет", max_length=500, null=True, blank=True)
    notes = models.TextField("Заметки", null=True, blank=True)
    created_by = models.BigIntegerField("Создано пользователем ID")

    def __str__(self):
        return self.uuid or f"Выплата #{self.id} ({self.amount})"

    class Meta(BaseEntity.Meta):
        db_table = "payouts"
        verbose_name = "Выплата"
        verbose_name_plural = "Выплаты"


class Notification(BaseEntity):
    app_user = models.ForeignKey(
        AppUser,
        on_delete=models.DO_NOTHING,
        db_column="app_user_id",
        related_name="notifications",
        verbose_name="Пользователь",
    )
    type = models.CharField("Тип", max_length=50, choices=NotificationType.choices)
    deeplink = models.CharField("Deeplink", max_length=500, null=True, blank=True)
    is_read = models.BooleanField("Прочитано", null=True, blank=True)
    is_pushed = models.BooleanField("Отправлено push-уведомление", null=True, blank=True)
    sent_at = models.DateTimeField("Дата отправки", null=True, blank=True)

    def __str__(self):
        return f"{self.type} для user #{self.app_user_id}"

    class Meta(BaseEntity.Meta):
        db_table = "notifications"
        verbose_name = "Уведомление"
        verbose_name_plural = "Уведомления"


class NotificationTranslation(UnmanagedModel):
    id = models.BigAutoField(primary_key=True, verbose_name="ID")
    notification = models.ForeignKey(
        Notification,
        on_delete=models.DO_NOTHING,
        db_column="notification_id",
        related_name="translations",
        verbose_name="Уведомление",
    )
    language = models.CharField("Язык", max_length=2, choices=Language.choices)
    title = models.CharField("Заголовок", max_length=255)
    body = models.TextField("Текст", null=True, blank=True)

    def __str__(self):
        return f"{self.title} ({self.language})"

    class Meta(UnmanagedModel.Meta):
        db_table = "notification_translations"
        verbose_name = "Перевод уведомления"
        verbose_name_plural = "Переводы уведомлений"
        constraints = [
            models.UniqueConstraint(
                fields=["notification", "language"],
                name="uq_notification_translation",
            )
        ]


class NotificationCampaign(BaseEntity):
    target_countries = models.TextField("Целевые страны")
    screen = models.CharField("Экран", max_length=50, choices=NotificationCampaignScreen.choices)
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.DO_NOTHING,
        db_column="campaign_id",
        null=True,
        blank=True,
        related_name="notification_campaigns",
        verbose_name="Кампания",
    )
    deeplink = models.CharField("Deeplink", max_length=500, null=True, blank=True)
    scheduled_at = models.DateTimeField("Запланировано на", null=True, blank=True)
    sent_at = models.DateTimeField("Дата отправки", null=True, blank=True)
    status = models.CharField(
        "Статус", max_length=20, choices=NotificationCampaignStatus.choices, null=True, blank=True
    )
    recipients_count = models.IntegerField("Количество получателей", null=True, blank=True)
    created_by = models.BigIntegerField("Создано пользователем ID")

    def __str__(self):
        return f"Кампания уведомлений #{self.id}"

    class Meta(BaseEntity.Meta):
        db_table = "notification_campaigns"
        verbose_name = "Кампания уведомлений"
        verbose_name_plural = "Кампании уведомлений"


class NotificationCampaignTranslation(UnmanagedModel):
    id = models.BigAutoField(primary_key=True, verbose_name="ID")
    notification_campaign = models.ForeignKey(
        NotificationCampaign,
        on_delete=models.DO_NOTHING,
        db_column="notification_campaign_id",
        related_name="translations",
        verbose_name="Кампания уведомлений",
    )
    language = models.CharField("Язык", max_length=2, choices=Language.choices)
    title = models.CharField("Заголовок", max_length=255)
    body = models.TextField("Текст", null=True, blank=True)

    def __str__(self):
        return f"{self.title} ({self.language})"

    class Meta(UnmanagedModel.Meta):
        db_table = "notification_campaign_translations"
        verbose_name = "Перевод кампании уведомлений"
        verbose_name_plural = "Переводы кампаний уведомлений"
        constraints = [
            models.UniqueConstraint(
                fields=["notification_campaign", "language"],
                name="uq_notification_campaign_translation",
            )
        ]
