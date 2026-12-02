

# Login Lab

A minimal Flask login application for practising web penetration testing
locally. It runs in two modes:

- **Hardened (default):** rate limiting, CSRF protection, generic error
  messages, secure session handling, and security headers.
- **Vulnerable (`VULN_MODE=1`):** deliberately weakened for practice.

## ⚠️ Disclaimer

This project is for **educational and practice purposes only**. It contains
intentional security weaknesses and publicly listed credentials. It must
**not** be deployed, exposed to a network, or used in any real or production
environment, and none of its code or credentials should be reused in real
systems. Only test systems you own or have explicit written permission to
test.

The author provides this software "as is" and accepts **no responsibility or
liability** for any misuse, damage, or loss arising from ignoring this
disclaimer. By using this project, you accept full responsibility for your
actions.

## Requirements

- Python 3.9 or newer
- pip
- Git (only needed to clone the repository)

## Setup

1. **Get the code**
   ```bash
   git clone https://github.com/<your-username>/login-lab.git
   cd login-lab
   ```
   Alternatively, download the ZIP from GitHub, extract it, and open a
   terminal in the extracted folder.

2. **Create a virtual environment**

   macOS / Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   Windows (PowerShell):
   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```
   Windows (cmd):
   ```bat
   python -m venv venv
   venv\Scripts\activate.bat
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate the user accounts**
   ```bash
   python create_users.py
   ```
   This creates `users.json` with hashed passwords.

5. **Run in hardened mode**
   ```bash
   python app.py
   ```

6. **Open the app** at <http://127.0.0.1:5000>

7. **Stop the server** with `Ctrl+C`.

## Running in vulnerable mode

macOS / Linux:
```bash
VULN_MODE=1 python app.py
```
Windows (PowerShell):
```powershell
$env:VULN_MODE="1"; python app.py
```
Windows (cmd):
```bat
set VULN_MODE=1 && python app.py
```
The terminal prints the active mode on startup.

## Test accounts

| Username | Password |
|---|---|
| admin | Adm!n-7Qx#92vL |
| alice | Summer2024 |
| bob | bob12345 |
| carol | Tr0ub4dor&3 |
| dave | qwerty |
| eve | P@ssw0rd! |
| frank | correct-horse-battery |
| grace | G7r#kP2$mWz9 |

## What the vulnerable mode changes

| Area | Hardened | Vulnerable |
|---|---|---|
| Rate limiting | 5 failures / 60 s | None |
| Error messages | Generic | Distinct (user enumeration) |
| CSRF token | Enforced | Not enforced |
| Session cookie | HttpOnly, SameSite=Strict | No flags |
| Secret key | Random per start | Guessable |
| Security headers | CSP, X-Frame-Options, etc. | Removed |

## Troubleshooting

- `users.json not found`: run `python create_users.py`.
- `ModuleNotFoundError: flask`: activate the virtual environment, then rerun
  `pip install -r requirements.txt`.
- `Address already in use`: another program is using port 5000. Stop it, or
  change `port=5000` in `app.py`.

## License

MIT. See `LICENSE`.