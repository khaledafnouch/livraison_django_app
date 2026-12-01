from django.conf import settings


def app_globals(request):
    return {
        "google_maps_api_key": getattr(settings, "GOOGLE_MAPS_API_KEY", ""),
        "active_role": request.session.get("active_role", "client"),
    }
