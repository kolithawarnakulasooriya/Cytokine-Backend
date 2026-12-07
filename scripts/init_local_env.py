"""Generate development-only local secrets without printing them or replacing a file."""

import os
from pathlib import Path
from secrets import token_hex


def main() -> None:
    path = Path(__file__).resolve().parents[1] / ".env"
    password = token_hex(32)
    content = f"""# Generated for isolated loopback development. Never commit this file.
CYTOKINE_ENV=development
CYTOKINE_LOCAL_DB_PASSWORD={password}
CYTOKINE_LOCAL_DB_PORT=55432
CYTOKINE_DATABASE_URL=postgresql+psycopg://cytokine_local:{password}@127.0.0.1:55432/cytokine_local
CYTOKINE_ALLOWED_ORIGINS=http://localhost:5173
CYTOKINE_BIND_HOST=127.0.0.1
CYTOKINE_ALLOW_INSECURE_LOCAL_COOKIE=true
CYTOKINE_CSRF_SIGNING_KEY={token_hex(32)}
CYTOKINE_CURSOR_SIGNING_KEY={token_hex(32)}
CYTOKINE_TEST_DATABASE_URL=postgresql+psycopg://cytokine_local:{password}@127.0.0.1:55432/cytokine_test_harness
CYTOKINE_TEST_ALLOW_DISPOSABLE=yes
"""
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise SystemExit(
            ".env already exists; keep it or move it deliberately before generation."
        ) from None
    with os.fdopen(fd, "w") as file:
        file.write(content)
    print("Created .env (mode 0600) with independent random development keys and DB password.")


if __name__ == "__main__":
    main()
