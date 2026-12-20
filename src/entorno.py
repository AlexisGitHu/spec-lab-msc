"""Configuración compartida de SpecLab: raíz del proyecto, .env, registro y errores TLS.

Al importarse carga el fichero .env de la raíz del proyecto. Los demás módulos deben importar
este módulo antes de leer variables de entorno.

La verificación HTTPS no necesita código: httpx (usado por openai y langchain-openai) lee
SSL_CERT_FILE del entorno. load_dotenv no sobrescribe variables ya definidas en el sistema, así
que un SSL_CERT_FILE del shell tiene prioridad sobre el de .env.
"""

import logging
import os
import ssl
from logging.handlers import RotatingFileHandler
from pathlib import Path

import httpx2
from dotenv import load_dotenv

RAIZ: Path = next(
    p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists()
)
load_dotenv(RAIZ / ".env")

# SSL_CERT_FILE lo lee httpx tal cual: una ruta relativa se resolvería contra la carpeta desde la
# que se lanza el proceso. Si es relativa y el fichero existe en la raíz, se fija como absoluta.
_certificado = os.environ.get("SSL_CERT_FILE", "").strip()
if (
    _certificado
    and not Path(_certificado).is_absolute()
    and (RAIZ / _certificado).exists()
):
    os.environ["SSL_CERT_FILE"] = str(RAIZ / _certificado)

FORMATO_REGISTRO = "%(asctime)s %(levelname)s %(name)s: %(message)s"
MARCA_HANDLER = "_speclab"
LOGGERS_RUIDOSOS = ("httpx", "httpcore", "openai")

logger = logging.getLogger(__name__)


class FormatoConsola(logging.Formatter):
    """Formato de consola sin trazas: la traza completa solo va al fichero de registro."""

    def format(self, record: logging.LogRecord) -> str:
        copia = logging.makeLogRecord(record.__dict__)
        copia.exc_info = None
        copia.exc_text = None
        copia.stack_info = None
        return super().format(copia)


def ruta_proyecto(valor: str) -> Path:
    """Devuelve la ruta indicada; si es relativa, la resuelve contra la raíz del proyecto."""
    ruta = Path(valor)
    return ruta if ruta.is_absolute() else RAIZ / ruta


def configurar_registro() -> None:
    """Configura el registro de la aplicación una sola vez, aunque Streamlit reejecute el script."""
    raiz = logging.getLogger()
    if any(getattr(handler, MARCA_HANDLER, False) for handler in raiz.handlers):
        return

    nivel = getattr(logging, os.getenv("LOG_LEVEL", "INFO").strip().upper(), None)
    if not isinstance(nivel, int):
        nivel = logging.INFO
    formato = logging.Formatter(FORMATO_REGISTRO)

    fichero = ruta_proyecto(os.getenv("LOG_FILE", "").strip() or "logs/speclab.log")
    fichero.parent.mkdir(parents=True, exist_ok=True)
    manejador_fichero = RotatingFileHandler(
        fichero, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    manejador_consola = logging.StreamHandler()
    manejador_fichero.setFormatter(formato)
    manejador_consola.setFormatter(FormatoConsola(FORMATO_REGISTRO))
    for manejador in (manejador_fichero, manejador_consola):
        setattr(manejador, MARCA_HANDLER, True)
        raiz.addHandler(manejador)
    raiz.setLevel(nivel)

    for nombre in LOGGERS_RUIDOSOS:
        logging.getLogger(nombre).setLevel(logging.WARNING)
    logger.info(
        "Registro configurado: nivel %s, fichero %s",
        logging.getLevelName(nivel),
        fichero,
    )


def problema_certificado() -> str | None:
    """Comprueba SSL_CERT_FILE y devuelve un mensaje con el problema y su arreglo, o None.

    Detecta los fallos habituales antes de que OpenSSL lance un error poco legible
    (NO_CERTIFICATE_OR_CRL_FOUND): ruta inexistente, carpeta en lugar de fichero, fichero vacío
    y certificado binario (DER) en lugar de texto PEM.
    """
    valor = os.environ.get("SSL_CERT_FILE", "").strip()
    if not valor:
        return None
    ruta = Path(valor)
    if not ruta.exists():
        return f"SSL_CERT_FILE apunta a {ruta}, que no existe. Revisa la ruta en .env."
    if ruta.is_dir():
        dentro = ", ".join(sorted(p.name for p in ruta.iterdir())[:5]) or "nada"
        return (
            f"SSL_CERT_FILE apunta a la carpeta {ruta} (contiene: {dentro}). Debe apuntar al "
            "fichero del certificado, p. ej. SSL_CERT_FILE=certs/<carpeta>/<fichero>.crt."
        )
    contenido = ruta.read_bytes()
    if not contenido.strip():
        return f"El certificado {ruta} está vacío."
    if b"-----BEGIN CERTIFICATE-----" not in contenido:
        destino = RAIZ / "certs" / "ca.crt"
        return (
            f"El certificado {ruta} no está en formato PEM (probablemente es DER, binario). "
            f"Conviértelo con: openssl x509 -inform der -in {ruta} -out {destino} "
            "y pon SSL_CERT_FILE=certs/ca.crt en .env."
        )
    try:
        ssl.create_default_context(cafile=str(ruta))
    except ssl.SSLError as error:
        return f"El certificado {ruta} no se puede cargar: {error}"
    return None


def certificado_httpx() -> str | bool:
    """Devuelve la configuración TLS para los clientes HTTP compartidos."""
    valor = os.environ.get("SSL_CERT_FILE", "").strip()
    return valor or False


def cliente_http() -> httpx2.Client:
    """Crea un cliente HTTP síncrono con la política TLS configurada."""
    certificado = certificado_httpx()
    return httpx2.Client(
        verify=certificado,
        trust_env=bool(certificado),
    )


def cliente_http_async() -> httpx2.AsyncClient:
    """Crea un cliente HTTP asíncrono con la política TLS configurada."""
    certificado = certificado_httpx()
    return httpx2.AsyncClient(
        verify=certificado,
        trust_env=bool(certificado),
    )


def es_error_certificado(error: BaseException) -> bool:
    """Indica si el error, o alguna de sus causas, es un fallo de verificación del certificado."""
    vistos: set[int] = set()
    actual: BaseException | None = error
    while actual is not None and id(actual) not in vistos:
        vistos.add(id(actual))
        if isinstance(actual, ssl.SSLCertVerificationError):
            return True
        if "CERTIFICATE_VERIFY_FAILED" in str(actual):
            return True
        actual = actual.__cause__ or actual.__context__
    return False
