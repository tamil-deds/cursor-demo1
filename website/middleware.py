from django.conf import settings
from django.shortcuts import redirect


class CanonicalHostMiddleware:
    """Redirect public aliases (e.g. apex) to CANONICAL_HOST. Skip probes and internal hosts."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        canonical = getattr(settings, "CANONICAL_HOST", "") or ""
        if not canonical or request.path == "/healthz":
            return self.get_response(request)
        host = request.get_host().split(":")[0]
        public_hosts = getattr(settings, "PUBLIC_HOSTS", None) or [canonical]
        if host in public_hosts and host != canonical:
            scheme = "https" if not settings.DEBUG else request.scheme
            return redirect(f"{scheme}://{canonical}{request.get_full_path()}", permanent=True)
        return self.get_response(request)
