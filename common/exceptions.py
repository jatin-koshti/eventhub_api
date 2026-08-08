from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Returns standardized JSON error responses across the API.
    """
    response = exception_handler(exc, context)

    if response is not None:
        custom_response_data = {
            "success": False,
            "status_code": response.status_code,
            "message": "An error occurred while processing your request.",
            "errors": response.data
        }
        
        # Human readable top-level message if detail exists
        if isinstance(response.data, dict) and "detail" in response.data:
            custom_response_data["message"] = str(response.data["detail"])
        elif isinstance(response.data, list) and len(response.data) > 0:
            custom_response_data["message"] = str(response.data[0])

        return Response(custom_response_data, status=response.status_code)

    return Response({
        "success": False,
        "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
        "message": "Internal Server Error",
        "errors": str(exc)
    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
