from django.conf import settings


class StatsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.totals = {"all": 0, "2xx": 0, "4xx": 0, "5xx": 0}

    def __call__(self, request):
        response = self.get_response(request)
        self.totals["all"] += 1
        bucket = {2: "2xx", 4: "4xx", 5: "5xx"}.get(response.status_code // 100)
        if bucket:
            self.totals[bucket] += 1

        t = self.totals
        message = f"all={t['all']} 2xx={t['2xx']} 4xx={t['4xx']} 5xx={t['5xx']}"
        print("REQUEST-STATS", message)

        target = getattr(settings, "MONITOR_LOG", None)
        if target:
            with open(target, "a", encoding="utf-8") as stream:
                stream.write(message + "\n")
        return response
