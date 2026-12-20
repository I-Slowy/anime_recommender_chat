import hashlib
import hmac
import re
import secrets
import uuid

import psycopg
from psycopg.rows import dict_row

from constantes import MIN_USERNAME_LENGTH, MAX_USERNAME_LENGTH, MIN_PASSWORD_LENGTH, MAX_DISPLAY_NAME_LENGTH

PASSWORD_ALGORITHM = "pbkdf2_sha256"
PASSWORD_ITERATIONS = 260_000
USERNAME_PATTERN = re.compile(rf"^[A-Za-z0-9_.-]{{{MIN_USERNAME_LENGTH},{MAX_USERNAME_LENGTH}}}$")


class AuthError(ValueError):
    """Erro de validação/autenticação com mensagem amigável para o usuário."""


class InvalidUsernameError(AuthError):
    pass


class WeakPasswordError(AuthError):
    pass


class UsernameAlreadyExistsError(AuthError):
    pass


def init_user_tables(pool):
    """Cria a tabela de usuários da aplicação (idempotente)."""
    with pool.connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS app_users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS app_users_username_lower_idx
            ON app_users (LOWER(username))
            """
        )


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return f"{PASSWORD_ALGORITHM}${PASSWORD_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        algorithm, iterations, salt_hex, digest_hex = encoded_hash.split("$")
        if algorithm != PASSWORD_ALGORITHM:
            return False
        salt = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
        actual_digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iterations))
        return hmac.compare_digest(actual_digest, expected_digest)
    except (AttributeError, TypeError, ValueError):
        return False


# Hash descartável usado para manter o tempo de resposta parecido quando o usuário não existe.
_DUMMY_PASSWORD_HASH = hash_password("dummy-password-for-timing")


def validate_username(username: str) -> str:
    username = (username or "").strip()
    if not USERNAME_PATTERN.match(username):
        raise InvalidUsernameError(
            f"O usuário deve ter de {MIN_USERNAME_LENGTH} a {MAX_USERNAME_LENGTH} caracteres e conter apenas "
            "letras, números, ponto, hífen ou sublinhado."
        )
    return username


def validate_password(password: str) -> str:
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise WeakPasswordError(f"A senha deve ter pelo menos {MIN_PASSWORD_LENGTH} caracteres.")
    if len(password) > 128:
        raise WeakPasswordError("A senha deve ter no máximo 128 caracteres.")
    return password


def _public_user(row: dict) -> dict:
    return {
        "id": str(row["id"]),
        "username": row["username"],
        "display_name": row["display_name"],
        "created_at": row["created_at"],
    }


def create_user(pool, username: str, password: str, display_name: str = None) -> dict:
    username = validate_username(username)
    password = validate_password(password)
    display_name = (display_name or "").strip() or username
    if len(display_name) > MAX_DISPLAY_NAME_LENGTH:
        raise AuthError(f"O nome de exibição deve ter no máximo {MAX_DISPLAY_NAME_LENGTH} caracteres.")

    user_id = str(uuid.uuid4())
    password_hash = hash_password(password)
    try:
        with pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    INSERT INTO app_users (id, username, display_name, password_hash)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id, username, display_name, created_at
                    """,
                    (user_id, username, display_name, password_hash),
                )
                row = cur.fetchone()
    except psycopg.errors.UniqueViolation as exc:
        raise UsernameAlreadyExistsError("Esse nome de usuário já está em uso. Escolha outro.") from exc
    return _public_user(row)


def authenticate_user(pool, username: str, password: str):
    username = (username or "").strip()
    if not username or not password:
        return None
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, username, display_name, password_hash, created_at
                FROM app_users
                WHERE LOWER(username) = LOWER(%s)
                """,
                (username,),
            )
            row = cur.fetchone()
    if row is None:
        verify_password(password, _DUMMY_PASSWORD_HASH)
        return None
    if not verify_password(password, row["password_hash"]):
        return None
    return _public_user(row)


def get_user_by_id(pool, user_id: str):
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, username, display_name, created_at
                FROM app_users
                WHERE id = %s
                """,
                (str(user_id),),
            )
            row = cur.fetchone()
    return _public_user(row) if row else None
