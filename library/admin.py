from django.contrib import admin

from .models import Book, Loan, Member


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "isbn", "category", "available_copies", "total_copies")
    search_fields = ("title", "author", "isbn", "category")
    list_filter = ("category",)


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "joined_at")
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email")
    list_filter = ("role",)


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("book", "member", "issued_on", "due_date", "returned_on", "fine_amount", "fine_paid")
    search_fields = ("book__title", "member__user__username", "member__user__email")
    list_filter = ("issued_on", "due_date", "returned_on", "fine_paid")
    readonly_fields = ("fine_amount",)

    @admin.display(description="Fine (₹)")
    def fine_amount(self, obj):
        return obj.fine_amount
