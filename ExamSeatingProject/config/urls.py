
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from seating.views import dashboard, student_login, student_dashboard

urlpatterns = [
    path('admin/', admin.site.urls),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='login.html',
            redirect_authenticated_user=True,
        ),
        name='login',
    ),

    path(
        'student-login/',
        student_login,
        name='student_login',
    ),

    path('student-dashboard/', student_dashboard, name='student_dashboard'),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout',
    ),

    path('', dashboard, name='home'),

    path('api/', include('seating.urls')),
]
