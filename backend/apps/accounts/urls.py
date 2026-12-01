from django.urls import path

from . import views

urlpatterns = [
    path("auth/login", views.LoginView.as_view(), name="login"),
    path("auth/logout", views.LogoutView.as_view(), name="logout"),
    path("auth/me", views.MeView.as_view(), name="me"),
    path("auth/me/theme", views.ThemeView.as_view(), name="me-theme"),
    path("auth/change-password", views.ChangePasswordView.as_view(), name="change-password"),
    path("users", views.UserListCreateView.as_view(), name="users"),
    path("users/<int:pk>", views.UserDetailView.as_view(), name="user-detail"),
    path("users/<int:pk>/set-password", views.UserSetPasswordView.as_view(), name="user-set-password"),
    path("users/<int:pk>/activate", views.UserActivationView.as_view(active=True), name="user-activate"),
    path("users/<int:pk>/deactivate", views.UserActivationView.as_view(active=False), name="user-deactivate"),
    path("users/<int:pk>/performance", views.UserPerformanceView.as_view(), name="user-performance"),
]
