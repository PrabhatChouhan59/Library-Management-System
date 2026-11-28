from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Member(models.Model):
    """Extra library details and role information for a Django user."""

    MEMBER = "member"
    LIBRARIAN = "librarian"
    ROLE_CHOICES = [
        (MEMBER, "Member"),
        (LIBRARIAN, "Librarian"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="member")
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=MEMBER)
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    isbn = models.CharField(max_length=20, unique=True)
    category = models.CharField(max_length=100, blank=True)
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.available_copies > self.total_copies:
            raise ValidationError("Available copies cannot be greater than total copies.")

    def __str__(self):
        return f"{self.title} by {self.author}"


class Loan(models.Model):
    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="loans")
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="loans")
    issued_on = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    returned_on = models.DateField(null=True, blank=True)
    fine_paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["-issued_on", "-id"]

    def __str__(self):
        return f"{self.book.title} - {self.member}"

    @property
    def is_returned(self):
        return self.returned_on is not None

    @property
    def is_overdue(self):
        return not self.is_returned and timezone.localdate() > self.due_date

    @property
    def overdue_days(self):
        end_date = self.returned_on or timezone.localdate()
        return max((end_date - self.due_date).days, 0)

    @property
    def fine_amount(self):
        daily_fine = Decimal(str(settings.DAILY_FINE))
        return daily_fine * self.overdue_days
