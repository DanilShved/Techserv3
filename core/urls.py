from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from TechServ import views as techserv_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('TechServ.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='TechServ/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', techserv_views.register, name='register'),
    path('profile/', techserv_views.profile_view, name='profile'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
