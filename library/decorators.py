from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import Member


def librarian_required(view_func):
    """Allow only librarians and Django staff/superuser accounts."""
    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        member = getattr(request.user, "member", None)
        is_librarian = request.user.is_staff or request.user.is_superuser
        if member and member.role == Member.LIBRARIAN:
            is_librarian = True

        if not is_librarian:
            messages.error(request, "You need librarian access to view that page.")
            return redirect("book_list")
        return view_func(request, *args, **kwargs)

    return wrapped_view


def member_required(view_func):
    """Allow registered library members, but not librarian-only accounts."""
    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        member = getattr(request.user, "member", None)
        if member is None or member.role != Member.MEMBER:
            messages.error(request, "This page is available to library members only.")
            return redirect("book_list")
        return view_func(request, *args, **kwargs)

    return wrapped_view
