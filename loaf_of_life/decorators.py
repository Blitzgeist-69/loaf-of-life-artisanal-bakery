# Access check shared by every staff page
from functools import wraps

from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required


def staff_required(view):
    """
    Logged-out visitors are sent to log in.
    Logged-in customers who aren't staff get a 403.
    """
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper
