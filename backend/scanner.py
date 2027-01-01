
import re

def scan_code(code):
    vulnerabilities = []

    patterns = [
        {
            "name": "Possible SQL Injection",
            "pattern": r"execute\s*\(\s*.*%s"
        },
        {
            "name": "Possible Hardcoded Password",
            "pattern": r"password\s*=\s*['\"].+['\"]"
        },
        {
            "name": "Possible Unsafe Eval",
            "pattern": r"\beval\s*\("
        }
    ]

    for item in patterns:
        if re.search(item["pattern"], code, re.IGNORECASE):
            vulnerabilities.append({
                "name": item["name"],
                "severity": "High"
            })

    return vulnerabilities
