import time
import requests

from database import get_connection, save_log


def check_api(api_id):
    connection = get_connection()

    api = connection.execute(
        "SELECT * FROM apis WHERE id = ?",
        (api_id,)
    ).fetchone()

    connection.close()

    if not api:
        return {
            "success": False,
            "error": "API not found"
        }

    start_time = time.perf_counter()

    try:
        response = requests.get(
            api["url"],
            timeout=10
        )

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000,
            2
        )

        success = 1 if 200 <= response.status_code < 400 else 0

        error_message = None

        if not success:
            error_message = f"HTTP {response.status_code}"

        save_log(
            api_id=api_id,
            response_time=response_time,
            status_code=response.status_code,
            success=success,
            error_message=error_message
        )

        return {
            "api": api["name"],
            "url": api["url"],
            "response_time_ms": response_time,
            "status_code": response.status_code,
            "success": bool(success),
            "error": error_message
        }

    except requests.exceptions.Timeout:

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000,
            2
        )

        save_log(
            api_id=api_id,
            response_time=response_time,
            status_code=0,
            success=0,
            error_message="Request timeout"
        )

        return {
            "api": api["name"],
            "success": False,
            "error": "Request timeout"
        }

    except requests.exceptions.RequestException as error:

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000,
            2
        )

        save_log(
            api_id=api_id,
            response_time=response_time,
            status_code=0,
            success=0,
            error_message=str(error)
        )

        return {
            "api": api["name"],
            "success": False,
            "error": str(error)
        }