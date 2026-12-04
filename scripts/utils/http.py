import urllib.request
import json


def get_text(url: str, headers: dict[str, str], timeout: float = 60) -> str:

    '''
    Download a URL as text.

    Parameters
    ----------
     url:str
      The URL to fetch.
    
     headers:dict
      HTTP request headers.
    
     timeout:float
      Seconds before giving up.

    Returns
    -------
     response:str
      The response body decoded as UTF-8.
    '''
    
    req = urllib.request.Request(url, headers = headers)
    
    with urllib.request.urlopen(req, timeout = timeout) as resp:
        return resp.read().decode("utf-8")


def post_json(url: str, payload: dict, headers: dict[str, str], timeout: float = 30) -> dict:

    '''
    POST a JSON payload and decode the JSON response.

    Parameters
    ----------
     url:str
      The endpoint.

     payload:dict
      The body, serialized to JSON.

     headers:dict
      HTTP request headers.

     timeout:float
      Seconds before giving up.

    Returns
    -------
     response:dict
      The decoded JSON response (a JSON object).
    '''
    
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers = headers, method = "POST")
    
    with urllib.request.urlopen(req, timeout = timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))