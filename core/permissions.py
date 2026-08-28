from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.views import redirect_to_login
from functools import wraps

def role_required(allowed_roles):
    """
    Decorator for views that checks whether the logged-in user has any of the allowed roles.
    If not, raises PermissionDenied (403).
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied
        return _wrapped_view
    return decorator

def admin_required(view_func):
    return role_required(['ADMIN'])(view_func)

def staff_required(view_func):
    return role_required(['ADMIN', 'EMPLOYEE', 'COORDINATOR'])(view_func)

def customer_required(view_func):
    return role_required(['ADMIN', 'CUSTOMER'])(view_func)


class RoleRequiredMixin(UserPassesTestMixin):
    """
    CBV mixin that checks whether the logged-in user has any of the allowed roles.
    """
    allowed_roles = []

    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        return self.request.user.role in self.allowed_roles


class AdminRequiredMixin(RoleRequiredMixin):
    allowed_roles = ['ADMIN']


class StaffRequiredMixin(RoleRequiredMixin):
    allowed_roles = ['ADMIN', 'EMPLOYEE', 'COORDINATOR']


class CustomerRequiredMixin(RoleRequiredMixin):
    allowed_roles = ['ADMIN', 'CUSTOMER']
