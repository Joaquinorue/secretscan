"""
Patrones de detección de secretos conocidos.

Cada patrón es una tupla (nombre, regex_compilado).
Fase 1: solo regex de patrones conocidos (sin entropía).
"""

import re

# (nombre_legible, patron_regex)
PATTERNS = [
    ("AWS Access Key ID", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("AWS Secret Access Key (asignación)", re.compile(
        r"aws_secret_access_key\s*=\s*['\"][A-Za-z0-9/+=]{40}['\"]", re.IGNORECASE
    )),
    ("GitHub Personal Access Token", re.compile(r"ghp_[A-Za-z0-9]{36}")),
    ("GitHub OAuth Token", re.compile(r"gho_[A-Za-z0-9]{36}")),
    ("GitHub App Token", re.compile(r"(ghu|ghs)_[A-Za-z0-9]{36}")),
    ("GitHub Fine-grained PAT", re.compile(r"github_pat_[A-Za-z0-9_]{22,}")),
    ("Google API Key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("Slack Token", re.compile(r"xox[baprs]-[0-9A-Za-z\-]{10,}")),
    ("Slack Webhook", re.compile(r"hooks\.slack\.com/services/[A-Za-z0-9/]{20,}")),
    ("Stripe Live Secret Key", re.compile(r"sk_live_[0-9a-zA-Z]{20,}")),
    ("Stripe Live Publishable Key", re.compile(r"pk_live_[0-9a-zA-Z]{20,}")),
    ("Private Key Header", re.compile(
        r"-----BEGIN (RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"
    )),
    ("JSON Web Token (JWT)", re.compile(
        r"eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"
    )),
    ("Generic API Key (asignación)", re.compile(
        r"(api[_-]?key|apikey)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]", re.IGNORECASE
    )),
    ("Generic Secret (asignación)", re.compile(
        r"(secret|client[_-]?secret)\s*[:=]\s*['\"][A-Za-z0-9_\-\/+=]{12,}['\"]",
        re.IGNORECASE,
    )),
    ("Generic Password (asignación)", re.compile(
        r"password\s*[:=]\s*['\"][^'\"\s]{6,}['\"]", re.IGNORECASE
    )),
    ("Database Connection String", re.compile(
        r"(postgres|mysql|mongodb(\+srv)?)://[^:\s]+:[^@\s]+@", re.IGNORECASE
    )),
]


def scan_line(content: str):
    """
    Corre todos los patrones sobre una línea de texto.
    Devuelve una lista de nombres de patrones que hicieron match.
    """
    matches = []
    for name, pattern in PATTERNS:
        if pattern.search(content):
            matches.append(name)
    return matches
