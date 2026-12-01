from django.contrib.auth.backends import ModelBackend


class UsernameBackend(ModelBackend):
    """احراز هویت با نام کاربری (بدون حساسیت به حروف) و فقط برای حساب‌های فعال.

    سیستم مجوز Django استفاده نمی‌شود؛ مجوزها از apps.accounts.access خوانده می‌شوند.
    """

    def get_user_permissions(self, user_obj, obj=None):
        return set()

    def get_group_permissions(self, user_obj, obj=None):
        return set()

    def get_all_permissions(self, user_obj, obj=None):
        return set()
