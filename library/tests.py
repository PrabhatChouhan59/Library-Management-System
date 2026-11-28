from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Book, Loan, Member


@override_settings(DAILY_FINE="5.00")
class LoanFineTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username="reader", password="safe-test-password")
        self.member = Member.objects.create(user=user)
        self.book = Book.objects.create(
            title="Django Basics",
            author="A. Writer",
            isbn="9780000000001",
            total_copies=2,
            available_copies=1,
        )

    def test_fine_is_calculated_for_each_overdue_day(self):
        due_date = timezone.localdate() - timedelta(days=4)
        loan = Loan.objects.create(
            member=self.member,
            book=self.book,
            issued_on=due_date - timedelta(days=14),
            due_date=due_date,
            returned_on=due_date + timedelta(days=3),
        )

        self.assertEqual(loan.overdue_days, 3)
        self.assertEqual(str(loan.fine_amount), "15.00")

    def test_returning_on_due_date_has_no_fine(self):
        due_date = timezone.localdate()
        loan = Loan.objects.create(
            member=self.member,
            book=self.book,
            issued_on=due_date - timedelta(days=14),
            due_date=due_date,
            returned_on=due_date,
        )

        self.assertEqual(loan.fine_amount, 0)


class MemberBorrowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="priya", password="safe-test-password")
        Member.objects.create(user=self.user)
        self.book = Book.objects.create(
            title="Python for Everyone",
            author="S. Author",
            isbn="9780000000002",
            total_copies=1,
            available_copies=1,
        )
        self.client.login(username="priya", password="safe-test-password")

    def test_member_can_borrow_an_available_book(self):
        response = self.client.post(reverse("borrow_book", args=[self.book.pk]))

        self.book.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.book.available_copies, 0)
        self.assertEqual(Loan.objects.filter(member=self.user.member, book=self.book).count(), 1)

    def test_book_cannot_be_borrowed_when_no_copies_are_available(self):
        self.book.available_copies = 0
        self.book.save(update_fields=["available_copies"])

        self.client.post(reverse("borrow_book", args=[self.book.pk]))

        self.assertEqual(Loan.objects.filter(book=self.book).count(), 0)
