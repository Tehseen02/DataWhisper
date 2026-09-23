from django.db import models
from django.contrib.auth.models import User


# ==========================================
# PROFILE MODEL
# ==========================================

class Profile(models.Model):

    PLAN_CHOICES = (
        ('FREE', 'Free'),
        ('PRO', 'Pro'),
        ('PREMIUM', 'Premium'),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    profile_picture = models.ImageField(
        upload_to='profiles/',
        default='profiles/default.png'
    )

    banner = models.ImageField(
        upload_to='banners/',
        default='banners/default.jpg'
    )

    ai_credits = models.IntegerField(default=100)

    premium_plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default='FREE'
    )

    theme = models.CharField(
        max_length=20,
        default='dark'
    )

    bio = models.TextField(blank=True)

    linkedin = models.URLField(blank=True)

    github = models.URLField(blank=True)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.user.username


# ==========================================
# DATASET MODEL
# ==========================================

class Dataset(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    name = models.CharField(max_length=255)

    file = models.FileField(
        upload_to='datasets/'
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name


# ==========================================
# SAVED DASHBOARD MODEL
# ==========================================

class SavedDashboard(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)

    config = models.JSONField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title


# ==========================================
# ACTIVITY MODEL
# ==========================================

class Activity(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    action = models.CharField(max_length=255)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.action


# ==========================================
# SUBSCRIPTION MODEL
# ==========================================

class Subscription(models.Model):

    PLAN_CHOICES = (
        ("FREE", "Free"),
        ("PRO", "Pro"),
        ("PREMIUM", "Premium"),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default="FREE"
    )

    start_date = models.DateTimeField(
        auto_now_add=True
    )

    end_date = models.DateTimeField(
        null=True,
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.plan}"


# ==========================================
# PAYMENT MODEL
# ==========================================

class Payment(models.Model):

    PAYMENT_CHOICES = (
        ('upi', 'UPI'),
        ('gpay', 'Google Pay'),
        ('phonepe', 'PhonePe'),
        ('card', 'Card'),
    )

    PLAN_CHOICES = (
        ('PRO', 'PRO'),
        ('PREMIUM', 'PREMIUM'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default='PRO'
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        default='upi'
    )

    upi_id = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    transaction_id = models.CharField(
        max_length=200,
        default='TXN_DEMO'
    )

    razorpay_order_id = models.CharField(
        max_length=200,
        default='ORDER_DEMO'
    )

    razorpay_payment_id = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        default='PAYMENT_DEMO'
    )

    amount = models.IntegerField(
        default=499
    )

    status = models.CharField(
        max_length=20,
        default='SUCCESS'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user} - {self.plan}"


# ==========================================
# INVOICE MODEL
# ==========================================

class Invoice(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    plan = models.CharField(
        max_length=50
    )

    amount = models.IntegerField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.plan}"
    
    from django.db import models
from django.contrib.auth.models import User


class SavedDashboard(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    title = models.CharField(
        max_length=255
    )

    description = models.TextField()

    preview_image = models.ImageField(
        upload_to='dashboard_previews/',
        blank=True,
        null=True
    )

    charts = models.IntegerField(default=0)

    datasets = models.IntegerField(default=0)

    views = models.IntegerField(default=0)

    status = models.CharField(
        max_length=50,
        default='ACTIVE'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title