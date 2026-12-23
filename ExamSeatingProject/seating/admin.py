
from django.contrib import admin

from .models import (
    Student,
    StudentExam,
    Subject,
    SeatingAllocation,
    Seat,
    Room,
    Department,
    Exam,
    Invigilator,
)


class ReadOnlyAdmin(admin.ModelAdmin):
    """Allow viewing existing records without changing them."""

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# Register existing database tables as read-only.
admin.site.register(Student, ReadOnlyAdmin)
admin.site.register(Subject, ReadOnlyAdmin)
admin.site.register(SeatingAllocation, ReadOnlyAdmin)
admin.site.register(Seat, ReadOnlyAdmin)
admin.site.register(Room, ReadOnlyAdmin)
admin.site.register(Department, ReadOnlyAdmin)
admin.site.register(Exam, ReadOnlyAdmin)
admin.site.register(Invigilator, ReadOnlyAdmin)
