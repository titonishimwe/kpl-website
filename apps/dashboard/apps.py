from django.apps import AppConfig
from django.db.models.signals import post_migrate


class DashboardConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.dashboard"
    verbose_name = "Staff dashboard"

    def ready(self):
        from django.apps import apps

        from .roles import ensure_role_groups

        # This app has no models, so it gets no post_migrate of its own; hook auth's.
        post_migrate.connect(
            ensure_role_groups, sender=apps.get_app_config("auth"), dispatch_uid="dashboard_role_groups"
        )
