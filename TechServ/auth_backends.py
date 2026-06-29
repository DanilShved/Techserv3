from django.contrib.auth.backends import BaseBackend


class UserProfilePermissionBackend(BaseBackend):
    """Права проекта через роль в UserProfile."""

    def has_perm(self, user_obj, perm, obj=None):
        if not user_obj.is_active:
            return False
        if user_obj.is_superuser:
            return True

        codename = perm.split('.')[-1]
        profile = getattr(user_obj, 'profile', None)
        if profile is None:
            return False

        return profile.has_permission(codename)

    def has_module_perms(self, user_obj, app_label):
        if not user_obj.is_active:
            return False
        if user_obj.is_superuser:
            return True
        return app_label.lower() == 'techserv' and getattr(user_obj, 'profile', None) is not None
