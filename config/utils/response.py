from django.http import JsonResponse


def json_error(message, status=400):
    return JsonResponse({"error": message}, status=status)
