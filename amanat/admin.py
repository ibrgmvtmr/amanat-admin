from decimal import Decimal

from django.contrib import admin, messages
from django.db import transaction
from django.shortcuts import redirect
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils import timezone

from .models import (
    AdminUser,
    AppUser,
    Banner,
    # BannerTranslation,
    Campaign,
    # CampaignTranslation,
    # CampaignVerification,
    Comment,
    Donation,
    Notification,
    NotificationCampaign,
    NotificationCampaignTranslation,
    NotificationTranslation,
    OtpCode,
    PaymentMethod,
    Payout,
    ReferralLink,
    Report,
    ReportTranslation,
    UserCampaignView,
    VirtualAccount,
    VirtualAccountStatus,
    CampaignStatus,
)

admin.site.index_title = "Админ панель"


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ("slug", 'id', "status", "goal_amount", "raised_amount", "created_at", "approved_at")
    list_filter = ("status", "priority", "is_featured")
    search_fields = ("id", "uuid", "slug")
    actions = ("approve_campaigns",)
    readonly_fields = ("approve_action_button",)

    @staticmethod
    def _virtual_account_number(campaign_id: int) -> str:
        # Keep a stable unique 20-digit account number per campaign.
        return f"{campaign_id:020d}"

    def _ensure_virtual_account(self, campaign: Campaign) -> bool:
        _, created = VirtualAccount.objects.get_or_create(
            campaign=campaign,
            defaults={
                "account_number": self._virtual_account_number(campaign.id),
                "balance": Decimal("0.00"),
                "total_received": Decimal("0.00"),
                "total_spent": Decimal("0.00"),
                "status": VirtualAccountStatus.ACTIVE,
            },
        )
        return created

    def _approve_campaign(self, campaign: Campaign, admin_user_id: int) -> bool:
        campaign.status = CampaignStatus.PUBLISHED
        campaign.approved_at = timezone.now()
        campaign.approved_by = admin_user_id
        campaign.save(update_fields=["status", "approved_at", "approved_by", "updated_at"])
        return self._ensure_virtual_account(campaign)

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "<int:campaign_id>/approve/",
                self.admin_site.admin_view(self.approve_campaign_view),
                name="amanat_campaign_approve",
            ),
        ]
        return custom_urls + urls

    @admin.display(description="Одобрение")
    def approve_action_button(self, obj):
        if not obj or not obj.pk:
            return "Сохраните объект, чтобы одобрить кампанию"
        if obj.status == CampaignStatus.PUBLISHED:
            return "Кампания уже одобрена"
        approve_url = reverse("admin:amanat_campaign_approve", args=[obj.pk])
        return format_html('<a class="button" href="{}">Одобрить кампанию</a>', approve_url)

    def approve_campaign_view(self, request, campaign_id):
        campaign = self.get_object(request, str(campaign_id))
        if campaign is None:
            self.message_user(request, "Кампания не найдена.", level=messages.ERROR)
            return redirect("admin:amanat_campaign_changelist")

        with transaction.atomic():
            created_account = self._approve_campaign(campaign, request.user.id)

        self.message_user(
            request,
            "Кампания одобрена. "
            + ("Виртуальный счет создан." if created_account else "Виртуальный счет уже существовал."),
            level=messages.SUCCESS,
        )
        return redirect("admin:amanat_campaign_change", campaign.id)

    @admin.action(description="Одобрить выбранные кампании")
    def approve_campaigns(self, request, queryset):
        created_accounts = 0
        approved_count = 0
        with transaction.atomic():
            for campaign in queryset.select_for_update():
                created_account = self._approve_campaign(campaign, request.user.id)
                approved_count += 1
                if created_account:
                    created_accounts += 1

        self.message_user(
            request,
            (
                f"Одобрено кампаний: {approved_count}. "
                f"Создано виртуальных счетов: {created_accounts}."
            ),
            level=messages.SUCCESS,
        )

    def save_model(self, request, obj, form, change):
        previous_status = None
        if change:
            previous_status = (
                Campaign.objects.filter(pk=obj.pk).values_list("status", flat=True).first()
            )

        if obj.status == CampaignStatus.PUBLISHED and previous_status != CampaignStatus.PUBLISHED:
            obj.approved_at = obj.approved_at or timezone.now()
            obj.approved_by = obj.approved_by or request.user.id

        super().save_model(request, obj, form, change)

        if obj.status == CampaignStatus.PUBLISHED:
            self._ensure_virtual_account(obj)


admin.site.register(
    [
        AppUser,
        AdminUser,
        OtpCode,
        # CampaignTranslation,
        VirtualAccount,
        # CampaignVerification,
        Banner,
        # BannerTranslation,
        Report,
        ReportTranslation,
        Comment,
        ReferralLink,
        UserCampaignView,
        PaymentMethod,
        Donation,
        Payout,
        Notification,
        NotificationTranslation,
        NotificationCampaign,
        NotificationCampaignTranslation,
    ]
)
