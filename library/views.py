from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .decorators import librarian_required, member_required
from .forms import BookForm, LoanIssueForm, RegisterForm
from .models import Book, Loan, Member


def book_list(request):
    search_text = request.GET.get("q", "").strip()
    books = Book.objects.all()
    if search_text:
        books = books.filter(
            Q(title__icontains=search_text)
            | Q(author__icontains=search_text)
            | Q(category__icontains=search_text)
            | Q(isbn__icontains=search_text)
        )
    return render(request, "library/book_list.html", {"books": books, "search_text": search_text})


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "library/book_detail.html", {"book": book})


def register(request):
    if request.user.is_authenticated:
        return redirect("book_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your member account has been created.")
            return redirect("book_list")
    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {"form": form})


@member_required
def borrow_book(request, pk):
    if request.method != "POST":
        return redirect("book_detail", pk=pk)

    with transaction.atomic():
        book = get_object_or_404(Book.objects.select_for_update(), pk=pk)
        member = request.user.member
        active_loans = Loan.objects.filter(member=member, returned_on__isnull=True).count()
        already_borrowed = Loan.objects.filter(
            member=member, book=book, returned_on__isnull=True
        ).exists()

        if book.available_copies < 1:
            messages.error(request, "This book is currently unavailable.")
        elif active_loans >= settings.MAX_ACTIVE_LOANS:
            messages.error(request, f"You can have up to {settings.MAX_ACTIVE_LOANS} active loans.")
        elif already_borrowed:
            messages.warning(request, "You already have an active loan for this book.")
        else:
            Loan.objects.create(
                member=member,
                book=book,
                due_date=timezone.localdate() + timedelta(days=settings.LOAN_PERIOD_DAYS),
            )
            book.available_copies -= 1
            book.save(update_fields=["available_copies"])
            messages.success(request, "Book borrowed successfully. Check your loans for the due date.")

    return redirect("book_detail", pk=pk)


@member_required
def my_loans(request):
    loans = Loan.objects.filter(member=request.user.member).select_related("book")
    return render(request, "library/my_loans.html", {"loans": loans, "daily_fine": settings.DAILY_FINE})


@login_required
def return_loan(request, pk):
    if request.method != "POST":
        return redirect("my_loans")

    loan = get_object_or_404(Loan.objects.select_related("member", "member__user", "book"), pk=pk)
    member = getattr(request.user, "member", None)
    is_librarian = request.user.is_staff or request.user.is_superuser
    if member and member.role == Member.LIBRARIAN:
        is_librarian = True

    if not is_librarian and (member is None or loan.member_id != member.id):
        messages.error(request, "You cannot return another member's book.")
        return redirect("my_loans")

    with transaction.atomic():
        loan = Loan.objects.select_for_update().get(pk=pk)
        if loan.returned_on:
            messages.info(request, "This book has already been returned.")
        else:
            book = Book.objects.select_for_update().get(pk=loan.book_id)
            loan.returned_on = timezone.localdate()
            loan.save(update_fields=["returned_on"])
            book.available_copies = min(book.available_copies + 1, book.total_copies)
            book.save(update_fields=["available_copies"])
            if loan.fine_amount > 0:
                messages.warning(
                    request,
                    f"Book returned. The overdue fine is ₹{loan.fine_amount:.2f}.",
                )
            else:
                messages.success(request, "Book returned successfully. No fine is due.")

    if is_librarian:
        return redirect("librarian_dashboard")
    return redirect("my_loans")


@librarian_required
def librarian_dashboard(request):
    loans = Loan.objects.select_related("member__user", "book")[:25]
    context = {
        "total_books": Book.objects.count(),
        "total_members": Member.objects.filter(role=Member.MEMBER).count(),
        "active_loans": Loan.objects.filter(returned_on__isnull=True).count(),
        "overdue_loans": Loan.objects.filter(
            returned_on__isnull=True, due_date__lt=timezone.localdate()
        ).count(),
        "loans": loans,
    }
    return render(request, "library/librarian_dashboard.html", context)


@librarian_required
def issue_loan(request):
    if request.method == "POST":
        form = LoanIssueForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                book = get_object_or_404(
                    Book.objects.select_for_update(), pk=form.cleaned_data["book"].pk
                )
                member = form.cleaned_data["member"]
                active_loans = Loan.objects.filter(member=member, returned_on__isnull=True).count()
                already_borrowed = Loan.objects.filter(
                    member=member, book=book, returned_on__isnull=True
                ).exists()

                if book.available_copies < 1:
                    form.add_error("book", "This book is no longer available.")
                elif active_loans >= settings.MAX_ACTIVE_LOANS:
                    form.add_error(None, f"This member already has {settings.MAX_ACTIVE_LOANS} active loans.")
                elif already_borrowed:
                    form.add_error("book", "This member already has an active loan for this book.")
                else:
                    loan = form.save(commit=False)
                    loan.book = book
                    loan.save()
                    book.available_copies -= 1
                    book.save(update_fields=["available_copies"])
                    messages.success(request, "Loan created successfully.")
                    return redirect("librarian_dashboard")
    else:
        form = LoanIssueForm(
            initial={"due_date": timezone.localdate() + timedelta(days=settings.LOAN_PERIOD_DAYS)}
        )

    return render(request, "library/issue_loan.html", {"form": form})


@librarian_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Book added to the catalogue.")
            return redirect("librarian_dashboard")
    else:
        form = BookForm()

    return render(request, "library/book_form.html", {"form": form, "page_title": "Add a book"})


@librarian_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Book details updated.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = BookForm(instance=book)

    return render(request, "library/book_form.html", {"form": form, "page_title": "Edit book"})
