import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any, Dict, Optional

from app.domain.entities.usuario import RolUsuario
from app.domain.repositories.usuario_repository import UsuarioRepositoryInterface
from app.infrastructure.config.settings import settings


class AuthService:
    """
    Servicio de seguridad encargado de:
    - Hash y verificación de contraseñas con PBKDF2-HMAC-SHA256.
    - Generación y validación de tokens JWT (HS256, RFC 7519).
    - Creación inicial de los usuarios por defecto (admin y consulta).
    """

    PBKDF2_ITERATIONS = 310_000

    @staticmethod
    def _b64url_encode(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

    @staticmethod
    def _b64url_decode(segment: str) -> bytes:
        padding = "=" * (-len(segment) % 4)
        return base64.urlsafe_b64decode(segment + padding)

    @classmethod
    def hash_password(cls, password: str) -> str:
        salt = secrets.token_bytes(16)
        derived = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            cls.PBKDF2_ITERATIONS,
        )
        return f"pbkdf2_sha256${cls.PBKDF2_ITERATIONS}${salt.hex()}${derived.hex()}"

    @staticmethod
    def verify_password(plain_password: str, stored_hash: str) -> bool:
        try:
            alg, iter_str, salt_hex, hash_hex = stored_hash.split("$", 3)
            if alg != "pbkdf2_sha256":
                return False
            iterations = int(iter_str)
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(hash_hex)
            derived = hashlib.pbkdf2_hmac(
                "sha256",
                plain_password.encode("utf-8"),
                salt,
                iterations,
            )
            return hmac.compare_digest(derived, expected)
        except Exception:
            return False

    @classmethod
    def create_access_token(
        cls,
        subject: str,
        rol: str,
        expires_minutes: Optional[int] = None,
    ) -> str:
        now = int(time.time())
        ttl = (expires_minutes if expires_minutes is not None else settings.JWT_EXPIRE_MINUTES) * 60
        header = {"alg": "HS256", "typ": "JWT"}
        payload = {
            "sub": subject,
            "rol": rol,
            "iat": now,
            "exp": now + ttl,
        }
        header_b64 = cls._b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
        payload_b64 = cls._b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        signature = hmac.new(
            settings.JWT_SECRET_KEY.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        return f"{header_b64}.{payload_b64}.{cls._b64url_encode(signature)}"

    @classmethod
    def decode_access_token(cls, token: str) -> Optional[Dict[str, Any]]:
        try:
            parts = (token or "").split(".")
            if len(parts) != 3:
                return None
            header_b64, payload_b64, sig_b64 = parts
            signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
            expected_sig = hmac.new(
                settings.JWT_SECRET_KEY.encode("utf-8"),
                signing_input,
                hashlib.sha256,
            ).digest()
            actual_sig = cls._b64url_decode(sig_b64)
            if not hmac.compare_digest(actual_sig, expected_sig):
                return None

            header = json.loads(cls._b64url_decode(header_b64).decode("utf-8"))
            if header.get("alg") != "HS256":
                return None

            payload = json.loads(cls._b64url_decode(payload_b64).decode("utf-8"))
            exp = payload.get("exp")
            if not isinstance(exp, int) or int(time.time()) >= exp:
                return None
            return payload
        except Exception:
            return None

    @classmethod
    def asegurar_usuarios_iniciales(cls, repo: UsuarioRepositoryInterface) -> None:
        """
        Crea los usuarios iniciales 'admin' y 'consulta' si aún no existen
        y sus contraseñas están definidas en .env (DEFAULT_ADMIN_PASSWORD / DEFAULT_CONSULTA_PASSWORD).
        """
        if not repo.obtener_por_username("admin") and settings.DEFAULT_ADMIN_PASSWORD:
            repo.crear_usuario(
                username="admin",
                password_hash=cls.hash_password(settings.DEFAULT_ADMIN_PASSWORD),
                rol=RolUsuario.ADMIN.value,
                nombre_completo="Administrador del Sistema",
                activo=True,
            )
        if not repo.obtener_por_username("consulta") and settings.DEFAULT_CONSULTA_PASSWORD:
            repo.crear_usuario(
                username="consulta",
                password_hash=cls.hash_password(settings.DEFAULT_CONSULTA_PASSWORD),
                rol=RolUsuario.CONSULTA.value,
                nombre_completo="Usuario de Solo Consulta",
                activo=True,
            )
