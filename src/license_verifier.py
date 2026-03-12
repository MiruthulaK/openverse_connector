import requests

ALLOWED = ["cc0", "by", "by-sa", "pdm"]

def license_allowed(code):

    if code is None:
        return False

    return code.lower() in ALLOWED


def verify_source(url):

    try:
        r = requests.get(url, timeout=5)

        if r.status_code == 200:
            return "med"

    except:
        pass

    return "low"