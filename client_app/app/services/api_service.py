import requests
from flask import current_app, session

def api_request(method, endpoint, **kwargs):
    """
    Send an HTTP request from the client application
    to the backend REST API.
    """

    url = f"{current_app.config['API_BASE_URL']}{endpoint}"

    headers = kwargs.pop("headers", {})

    token = session.get("access_token")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            timeout=10,
            **kwargs
        )
        return response

    except requests.RequestException:
        current_app.logger.exception(
            "Unable to communicate with backend API."
        )
        return None
