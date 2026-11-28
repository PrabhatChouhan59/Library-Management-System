from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.book_list, name="book_list"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("books/<int:pk>/", views.book_detail, name="book_detail"),
    path("books/<int:pk>/borrow/", views.borrow_book, name="borrow_book"),
    path("books/<int:pk>/edit/", views.book_update, name="book_update"),
    path("my-loans/", views.my_loans, name="my_loans"),
    path("loans/<int:pk>/return/", views.return_loan, name="return_loan"),
    path("librarian/", views.librarian_dashboard, name="librarian_dashboard"),
    path("librarian/books/add/", views.book_create, name="book_create"),
    path("librarian/loans/issue/", views.issue_loan, name="issue_loan"),
]
