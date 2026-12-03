"""
URL configuration for Kigali Public Library (KPL) project.
"""

from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.http import Http404
from django.views.static import serve
import posixpath

# Uploads under these folders hold personal data (ID documents). They are served only
# through the dashboard, to staff with the Membership Officer role.
PRIVATE_MEDIA_DIRS = {"documents"}


def public_media(request, path):
    first = posixpath.normpath(path).lstrip("/").split("/", 1)[0]
    if first in PRIVATE_MEDIA_DIRS:
        raise Http404
    return serve(request, path, document_root=settings.MEDIA_ROOT)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
    path("", include("apps.core.urls")),
]

# Error Handlers
handler404 = "apps.core.views.custom_404"
handler403 = "apps.core.views.custom_403"
handler500 = "apps.core.views.custom_500"

# Gunicorn does not serve user uploads. This route covers event images, covers
# and profile photos; membership documents are excluded (see public_media).
urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", public_media),
]

if settings.DEBUG and settings.STATICFILES_DIRS:
    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATICFILES_DIRS[0],
    )
