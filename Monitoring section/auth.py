import requests
import json

LOGIN_URL = "https://us01governor.futuredge.com/api/api/login"

def get_token():
    login_body = {
        "loginType": "RiYSAGovernor",
        "loginuser": "admin",
        "pass": "FutureEdge@123",
        "tenant": "default"
    }

    res = requests.post(LOGIN_URL, json=login_body)
    res.raise_for_status()
    data = res.json()

    print("✔ Login Successful")
    return "Bearer " + data["token"]
