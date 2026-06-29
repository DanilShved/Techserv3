from functools import wraps

from django.shortcuts import redirect
from django.contrib import messages


def role_required(allowed_roles=None):
    """Декоратор для проверки роли пользователя"""
    allowed_roles = allowed_roles or []

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Пожалуйста, войдите в систему')
                return redirect('login')

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            if hasattr(request.user, 'profile'):
                user_role = request.user.profile.role
                if user_role in allowed_roles or user_role == 'admin':
                    return view_func(request, *args, **kwargs)

            messages.error(request, 'У вас нет доступа к этой странице')
            return redirect('home')

        return wrapped

    return decorator


def permission_required(permission):
    """Декоратор для проверки конкретного разрешения"""

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Пожалуйста, войдите в систему')
                return redirect('login')

            if request.user.has_perm(f'TechServ.{permission}'):
                return view_func(request, *args, **kwargs)

            messages.error(request, 'У вас нет прав для этого действия')
            return redirect('home')

        return wrapped

    return decorator
