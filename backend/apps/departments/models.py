from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Department(TimeStampedModel):
    code = models.SlugField("کد", max_length=50, unique=True)
    name = models.CharField("نام", max_length=100, unique=True)
    description = models.TextField("توضیحات", blank=True)
    is_active = models.BooleanField("فعال", default=True)
    sort_order = models.PositiveIntegerField("ترتیب نمایش", default=0)
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="UserDepartment", related_name="departments", blank=True
    )

    class Meta:
        db_table = "departments"
        ordering = ["sort_order", "name"]

    def __str__(self) -> str:
        return self.name


class UserDepartment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="department_links")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="member_links")
    joined_at = models.DateTimeField("تاریخ عضویت", auto_now_add=True)

    class Meta:
        db_table = "user_departments"
        constraints = [models.UniqueConstraint(fields=["user", "department"], name="user_department_unique")]
        indexes = [models.Index(fields=["department"], name="user_dept_department_idx")]
