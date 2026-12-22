import argparse
import base64
import binascii
import getpass
import io
import json
import os
from pathlib import Path
import re
import socket
import ssl
import sys
import tempfile
from urllib import error, request
import wave

MODEL = "gemini-3.8-flash-tts"
VOICE = "voice_uirpgtx5pqby"
API_BASE = "https://generativelanguage.googleapis.com/v1beta"
ENDPOINT = API_BASE + "/interactions"
PRIVATE_KEY_FILE = Path.home()/".config"/"lemo"/"gemini.key"
CHECK_TIMEOUT = 6
STYLE = (
    "Nárralo para un short de redes sociales. Mantén un ritmo natural y parejo. "
    "Haz una pausa de al menos 0,35 segundos entre oraciones. "
    "Pronuncia cada sílaba con claridad y deja que cada palabra se entienda. "
    "Transmite energía con la entonación."
)


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def make_payload(script, voice=VOICE):
    return {
        "model": MODEL,
        "input": [{
            "type": "user_input",
            "content": [{
                "type": "text",
                "text": script,
                "annotations": [{"type": "speech_metadata", "style": STYLE}],
            }],
        }],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
    }


def api_error(response, checking_voice):
    try:
        details = json.loads(response.read(65536)).get("error", {}).get("details", [])
    except (ValueError, OSError, AttributeError):
        details = []
    if not isinstance(details, list):
        details = []
    invalid_key_reasons = {
        "API_KEY_INVALID", "API_KEY_EXPIRED", "API_KEY_SERVICE_BLOCKED",
        "API_KEY_HTTP_REFERRER_BLOCKED", "API_KEY_IP_ADDRESS_BLOCKED",
    }
    reasons = {detail.get("reason") for detail in details if isinstance(detail, dict)
               and isinstance(detail.get("reason"), str)}
    code = response.code
    if code == 429:
        hint = "Google indicó un límite de solicitudes o de cuota. Revisa el límite del proyecto."
    elif code == 401 or reasons & invalid_key_reasons:
        hint = "Google rechazó la clave o sus restricciones."
    elif code == 403:
        hint = "El proyecto o la clave carecen de acceso a esta operación de Gemini."
    elif code == 404 and checking_voice:
        hint = "La voz no es visible para la clave de este proyecto. Verifica el ID y el proyecto de origen."
    elif code in {500, 502, 503, 504}:
        hint = "El servicio devolvió un error temporal."
    else:
        hint = "Revisa el recurso, el modelo y los parámetros de la solicitud."
    e = RuntimeError(f"Gemini respondió HTTP {code}. {hint}")
    if code == 429: e.retry_after = response.headers.get("Retry-After")
    return e


def transport_error(exc):
    cause = exc.reason if isinstance(exc, error.URLError) else exc
    if isinstance(cause, TimeoutError):
        return RuntimeError("La solicitud a Gemini agotó el tiempo sin respuesta HTTP.")
    if isinstance(cause, socket.gaierror):
        return RuntimeError("El entorno no pudo resolver el dominio de la API de Gemini.")
    if isinstance(cause, ssl.SSLError):
        return RuntimeError("Falló la conexión TLS con la API de Gemini.")
    return RuntimeError("No se pudo abrir la conexión a la API de Gemini.")


def check_connection():
    query = request.Request(API_BASE + "/models?pageSize=1", method="GET")
    try:
        with request.build_opener(NoRedirect()).open(query, timeout=CHECK_TIMEOUT) as response:
            return response.status
    except error.HTTPError as exc:
        return exc.code
    except (error.URLError, TimeoutError, OSError) as exc:
        raise transport_error(exc) from None


def read_json(query, timeout, checking_voice=False):
    try:
        with request.build_opener(NoRedirect()).open(query, timeout=timeout) as response:
            return json.load(response)
    except error.HTTPError as exc:
        raise api_error(exc, checking_voice) from None
    except (error.URLError, TimeoutError, OSError) as exc:
        raise transport_error(exc) from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RuntimeError("Gemini devolvió una respuesta que no es JSON válido.") from None


def verify_voice(voice, key):
    query = request.Request(f"{API_BASE}/voices/{voice}", headers={"x-goog-api-key": key}, method="GET")
    result = read_json(query, CHECK_TIMEOUT, checking_voice=True)
    voice_data = result.get("voice", result) if isinstance(result, dict) else {}
    if not isinstance(voice_data, dict) or voice_data.get("id") != voice:
        raise RuntimeError("Google respondió, pero no confirmó el identificador solicitado.")


def load_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key and PRIVATE_KEY_FILE.is_file():
        if PRIVATE_KEY_FILE.stat().st_mode & 0o077:
            raise RuntimeError("El archivo local de Gemini necesita permisos privados (0600).")
        key = PRIVATE_KEY_FILE.read_text(encoding="utf-8").strip()
    if not key and sys.stdin.isatty():
        key = getpass.getpass("Clave de Gemini: ").strip()
    if not key:
        raise RuntimeError("Falta la credencial Gemini en GEMINI_API_KEY o en el archivo privado del canal.")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", key):
        raise RuntimeError("La clave de Gemini tiene un formato inválido.")
    return key


def synthesize(payload, key):
    post = request.Request(
        ENDPOINT,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    result = read_json(post, timeout=100)
    if not isinstance(result, dict):
        raise RuntimeError("Gemini devolvió un formato de respuesta inesperado.")
    tracks = [
        item["data"]
        for step in result.get("steps", [])
        if step.get("type") == "model_output"
        for item in step.get("content", [])
        if item.get("type") == "audio" and item.get("data")
    ]
    if len(tracks) != 1:
        raise RuntimeError(f"Se esperaba una pista y Gemini devolvió {len(tracks)}.")
    try:
        wav = base64.b64decode(tracks[0], validate=True)
        with wave.open(io.BytesIO(wav), "rb") as audio:
            channels = audio.getnchannels()
            sample_width = audio.getsampwidth()
            frames = audio.getnframes()
            read_frames = audio.readframes(frames)
            if channels != 1 or sample_width != 2 or frames < 1:
                raise RuntimeError("Se esperaba audio WAV mono de 16 bits.")
            if len(read_frames) != frames * channels * sample_width:
                raise RuntimeError("La pista de audio está incompleta.")
    except (binascii.Error, wave.Error, EOFError):
        raise RuntimeError("Gemini devolvió una pista WAV inválida.") from None
    return wav


def main():
    parser = argparse.ArgumentParser(description="Genera la voz principal de Ingeniería Diaria.")
    parser.add_argument("guion", type=Path, nargs="?", help="Guion completo en español, en UTF-8.")
    parser.add_argument("salida", type=Path, nargs="?", help="Ruta de salida WAV.")
    parser.add_argument("--voz", help="ID de la voz de Gemini.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--mostrar-solicitud", action="store_true", help="Muestra el JSON sin hacer la solicitud.")
    modes.add_argument("--verificar", action="store_true", help="Comprueba la voz del canal sin sintetizar audio.")
    modes.add_argument("--comprobar-red", action="store_true", help="Comprueba si hay respuesta HTTP sin enviar la clave.")
    args = parser.parse_args()
    check = args.verificar or args.comprobar_red
    if check and (args.guion is not None or args.salida is not None):
        parser.error("La comprobación no usa archivos de guion ni salida.")
    if not check and args.guion is None:
        parser.error("Indica el archivo de guion.")
    voice = args.voz or VOICE
    if not re.fullmatch(r"voice_[A-Za-z0-9_-]+", voice):
        parser.error("El ID de voz debe empezar por voice_.")
    if not check and not args.mostrar_solicitud:
        if args.salida is None or args.salida.suffix.lower() != ".wav":
            parser.error("Indica un archivo de salida con extensión .wav.")
        if args.salida.exists():
            parser.error("La salida ya existe. Usa otra ruta para conservar el audio previo.")

    try:
        if args.comprobar_red:
            status = check_connection()
            print(f"El endpoint de Gemini devolvió HTTP {status} a la comprobación de red sin clave.")
            return 0
        if args.verificar:
            verify_voice(voice, load_key())
            print(f"HTTP 200. Gemini confirmó acceso a {voice}. La comprobación no generó audio.")
            return 0
        script = args.guion.read_text(encoding="utf-8-sig").strip()
        if not script:
            raise RuntimeError("El guion está vacío.")
        payload = make_payload(script, voice)
        if args.mostrar_solicitud:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        key = load_key()

        args.salida.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=args.salida.parent, delete=False) as pending:
            pending_path = Path(pending.name)
            try:
                pending.write(synthesize(payload, key))
                pending.close()
                pending_path.rename(args.salida)
            finally:
                pending_path.unlink(missing_ok=True)
        print(f"Audio original de Gemini guardado en {args.salida}")
        return 0
    except (OSError, RuntimeError, UnicodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
