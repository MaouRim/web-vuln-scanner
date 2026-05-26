import requests
import sys
from colorama import Fore, init

init(autoreset=True)

if len(sys.argv) != 2:
    print("Usage: python scanner.py <url>")
    sys.exit()

target = sys.argv[1]

if not target.startswith("http"):
    target = "https://" + target

print(Fore.CYAN + f"\n[+] Scanning Target: {target}\n")

try:
    response = requests.get(target, timeout=5)
except Exception as e:
    print(Fore.RED + f"[!] Connection Error: {e}")
    sys.exit()

print(Fore.YELLOW + "[*] Checking Security Headers...\n")

security_headers = [
    "Content-Security-Policy",
    "X-Frame-Options",
    "Strict-Transport-Security",
    "X-Content-Type-Options"
]

for header in security_headers:
    if header in response.headers:
        print(Fore.GREEN + f"[+] Found Header: {header}")
    else:
        print(Fore.RED + f"[-] Missing Header: {header}")

print(Fore.YELLOW + "\n[*] Testing XSS...\n")

xss_payload = "<script>alert('xss')</script>"

try:
    xss_url = f"{target}?q={xss_payload}"
    xss_response = requests.get(xss_url)

    if xss_payload in xss_response.text:
        print(Fore.RED + "[!] Possible XSS Vulnerability Detected")
    else:
        print(Fore.GREEN + "[+] No XSS Detected")

except:
    print(Fore.RED + "[!] XSS Test Failed")

print(Fore.YELLOW + "\n[*] Testing SQL Injection...\n")

sql_payload = "' OR '1'='1"

sql_errors = [
    "sql syntax",
    "mysql_fetch",
    "syntax error",
    "ORA-01756",
    "SQLite",
    "SQLSTATE"
]

try:
    sql_url = f"{target}?id={sql_payload}"
    sql_response = requests.get(sql_url)

    vulnerable = False

    for error in sql_errors:
        if error.lower() in sql_response.text.lower():
            vulnerable = True
            break

    if vulnerable:
        print(Fore.RED + "[!] Possible SQL Injection Vulnerability")
    else:
        print(Fore.GREEN + "[+] No SQLi Indicators Found")

except:
    print(Fore.RED + "[!] SQL Injection Test Failed")

print(Fore.YELLOW + "\n[*] Searching for Admin Pages...\n")

admin_paths = [
    "/admin",
    "/login",
    "/dashboard",
    "/admin/login",
    "/cpanel"
]

for path in admin_paths:
    url = target + path

    try:
        r = requests.get(url)

        if r.status_code == 200:
            print(Fore.GREEN + f"[+] Found Admin Page: {url}")

    except:
        pass

print(Fore.CYAN + "\n[+] Scan Complete\n")
