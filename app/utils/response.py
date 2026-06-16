from app.core import messages

def success_response(status_code: int, message: str, data=None):
    response = {
        messages.KEY_SUCCESS: True,
        messages.KEY_STATUS_CODE: status_code,
        messages.KEY_MESSAGE: message,
        messages.KEY_ERROR: None,
    }
    if data is not None:
        response[messages.KEY_DATA] = data
    return response


def error_response(status_code: int, message: str, error, data=None):
    response = {
        messages.KEY_SUCCESS: False,
        messages.KEY_STATUS_CODE: status_code,
        messages.KEY_MESSAGE: message,
        messages.KEY_ERROR: error,
    }
    if data is not None:
        response[messages.KEY_DATA] = data
    return response

