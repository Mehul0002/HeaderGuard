import socket
import ssl
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

# name: (what it does, how to fix)
HEADERS = {
    "Strict-Transport-Security": ("Forces browsers to use HTTPS", "max-age=31536000"),
    "Content-Security-Policy": ("Limits which scripts can run", "default-src 'self' (test first)"),
    "X-Content-Type-Options": ("Stops file type guessing", "nosniff"),
    "X-Frame-Options": ("Protects against clickjacking", "DENY or SAMEORIGIN"),
    "Referrer-Policy": ("Controls shared link information", "strict-origin-when-cross-origin"),
}


def check_headers(headers):
    present = [name for name in HEADERS if headers.get(name)]
    missing = [name for name in HEADERS if name not in present]
    return present, missing, len(present) * 100 // len(HEADERS)


def check_cookies(cookies):
    problems = []
    for cookie in cookies:
        name = cookie.split("=")[0]
        flags = [part.strip().lower() for part in cookie.split(";")[1:]]
        for flag in ("Secure", "HttpOnly"):
            if flag.lower() not in flags:
                problems.append(f"Cookie '{name}' has no {flag} flag")
    return problems


def ssl_days_left(host, port):
    context = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=10) as sock:
        with context.wrap_socket(sock, server_hostname=host) as secure:
            expires = ssl.cert_time_to_seconds(secure.getpeercert()["notAfter"])
    return int((expires - time.time()) // 86400)


def fetch(url):
    request = Request(url, headers={"User-Agent": "HeaderGuard/1.0"})
    try:
        with urlopen(request, timeout=10) as response:
            return response.url, response.status, response.headers
    except HTTPError as error:
        return error.url, error.code, error.headers


def main():
    if len(sys.argv) != 2:
        print("Use: headerguard https://your-site.com")
        return 2
    url = sys.argv[1] if "://" in sys.argv[1] else "https://" + sys.argv[1]
    if not url.startswith(("http://", "https://")):
        print("Only http and https links are supported.")
        return 2
    try:
        final_url, status, headers = fetch(url)
    except (OSError, ValueError) as error:
        print("Could not open the site:", error)
        return 2

    print(f"\nChecked: {final_url} (status {status})")
    if status >= 400:
        print("Warning: this is an error page, so results may differ from your real site.")

    parts = urlparse(final_url)
    if parts.scheme == "https":
        print("[OK]      HTTPS is used")
        try:
            days = ssl_days_left(parts.hostname, parts.port or 443)
            label = "[OK]     " if days > 30 else "[WARNING]"
            print(f"{label} SSL certificate expires in {days} days")
        except (OSError, ValueError) as error:
            print("[WARNING] Could not check the certificate:", error)
    else:
        print("[MISSING] HTTPS is not used. Install an SSL certificate.")

    present, missing, score = check_headers(headers)
    for name in present:
        print(f"[OK]      {name}")
    for name in missing:
        purpose, fix = HEADERS[name]
        print(f"[MISSING] {name}\n          Why: {purpose}\n          Fix: {fix}")
    for problem in check_cookies(headers.get_all("Set-Cookie") or []):
        print("[WARNING]", problem)

    print(f"\nHeader score: {score}/100")
    return 0 if score == 100 and parts.scheme == "https" else 1


if __name__ == "__main__":
    sys.exit(main())
