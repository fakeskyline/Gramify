import json
import math
import socket

SUPPORTED_BOT_API_VERSION = "10.5"
MIN_SUPPORTED_BOT_API_VERSION = "6.0"


def _serialize(value):
    """Convert Gramify data objects into JSON-compatible Bot API values."""
    if hasattr(value, "to_dict") and callable(value.to_dict):
        return _serialize(value.to_dict())
    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialize(item) for item in value]
    return value

try:
    import urllib3
except ImportError:
    urllib3 = None
try:
    import requests
except ImportError:
    requests = None

from .exceptions import TelegramError, SecurityError, ValidationError
from .security import MAX_UPLOAD_BYTES, safe_filename
from .logger import get_logger
from ._fastpath import camel_case

log = get_logger("gramify.api")


def _camel(name):
    return camel_case(name)


_SOCKET_OPTIONS = [
    (socket.IPPROTO_TCP, socket.TCP_NODELAY, 1),
    (socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1),
]


class TelegramAPI:
    def __init__(self, token, pool_size=16, timeout=30.0,
                 connect_timeout=5.0, retries=0, http_backend="auto"):
        if not token or not isinstance(token, str):
            raise SecurityError("Token must be a non-empty string")
        if ":" not in token:
            raise SecurityError("Token has invalid format")
        if http_backend not in ("auto", "urllib3", "requests"):
            raise ValidationError("http_backend must be auto, urllib3, or requests")
        if (not isinstance(pool_size, int) or isinstance(pool_size, bool)
                or pool_size < 1):
            raise ValidationError("pool_size must be a positive integer")
        for name, value in (("timeout", timeout),
                            ("connect_timeout", connect_timeout)):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or value <= 0):
                raise ValidationError(f"{name} must be a positive finite number")
        if (not isinstance(retries, int) or isinstance(retries, bool)
                or retries < 0):
            raise ValidationError("retries must be a non-negative integer")

        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.file_url = f"https://api.telegram.org/file/bot{token}"
        self.timeout, self.connect_timeout = timeout, connect_timeout
        self.pool_size, self.retries = pool_size, retries
        self._requested_backend = http_backend
        self._http = None
        self._requests_session = None

        if http_backend == "requests":
            self._activate_requests()
        elif urllib3 is not None:
            self._activate_urllib3()
        elif http_backend == "auto" and requests is not None:
            self._activate_requests()
        else:
            raise ImportError("urllib3 is required; install it with pip.")

    def _activate_urllib3(self):
        retry_policy = False
        if self.retries:
            retry_policy = urllib3.Retry(
                self.retries, backoff_factor=0.1, status_forcelist=None,
                connect=self.retries, read=0, redirect=0, raise_on_status=False,
            )
        self._http = urllib3.PoolManager(
            num_pools=self.pool_size, maxsize=self.pool_size, block=True,
            timeout=urllib3.Timeout(connect=self.connect_timeout, read=self.timeout),
            retries=retry_policy, socket_options=_SOCKET_OPTIONS,
        )
        self._active_backend = "urllib3"

    def _activate_requests(self):
        if requests is None:
            raise ImportError('Install fallback with pip install "gramify[requests]".')
        self._requests_session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=self.pool_size, pool_maxsize=self.pool_size,
            max_retries=self.retries, pool_block=True,
        )
        self._requests_session.mount("http://", adapter)
        self._requests_session.mount("https://", adapter)
        self._active_backend = "requests"

    def _requests_call(self, method, url, body=None, headers=None, fields=None,
                       request_timeout=None):
        read_timeout = self.timeout if request_timeout is None else request_timeout
        kwargs = {"timeout": (self.connect_timeout, read_timeout)}
        if fields is not None:
            data, files = {}, {}
            for key, value in fields.items():
                (files if isinstance(value, tuple) else data)[key] = value
            kwargs.update(data=data, files=files)
        else:
            kwargs.update(data=body, headers=headers)
        return self._requests_session.request(method, url, **kwargs).content

    def _request(self, method, url, body=None, headers=None, fields=None,
                 request_timeout=None):
        if self._active_backend == "requests":
            try:
                return self._requests_call(
                    method, url, body, headers, fields, request_timeout
                )
            except requests.RequestException as e:
                raise TelegramError(f"HTTP error: {e}") from e

        timeout_options = {}
        if request_timeout is not None:
            timeout_options["timeout"] = urllib3.Timeout(
                connect=self.connect_timeout, read=request_timeout
            )
        try:
            if fields is not None:
                return self._http.request(
                    "POST", url, fields=fields, **timeout_options
                ).data
            return self._http.request(
                method, url, body=body, headers=headers, **timeout_options
            ).data
        except urllib3.exceptions.HTTPError as primary_error:
            if self._requested_backend != "auto" or requests is None:
                raise TelegramError(f"HTTP error: {primary_error}") from primary_error
            log.warning("urllib3 failed; switching to requests: %s", primary_error)
            self._activate_requests()
            try:
                return self._requests_call(
                    method, url, body, headers, fields, request_timeout
                )
            except requests.RequestException as fallback_error:
                raise TelegramError(f"HTTP fallback failed: {fallback_error}") from fallback_error

    def call(self, method, files=None, **params):
        request_timeout = params.pop("request_timeout", None)
        if request_timeout is not None and (
            isinstance(request_timeout, bool)
            or not isinstance(request_timeout, (int, float))
            or not math.isfinite(request_timeout)
            or request_timeout <= 0
        ):
            raise ValidationError(
                "request_timeout must be a positive finite number"
            )

        params = _serialize(params)
        url = f"{self.base_url}/{_camel(method)}"
        try:
            if files:
                raw = self._request(
                    "POST", url,
                    fields=self._build_multipart(files, params),
                    request_timeout=request_timeout,
                )
            else:
                body = json.dumps(params, ensure_ascii=False, separators=(",", ":")).encode()
                raw = self._request(
                    method="POST", url=url, body=body,
                    headers={"Content-Type": "application/json"},
                    request_timeout=request_timeout,
                )
        except TelegramError:
            raise
        except Exception as e:
            log.error("HTTP error calling %s: %s", method, e)
            raise TelegramError(f"HTTP error: {e}") from e
        return self._parse(raw)

    @staticmethod
    def _check_file_response(status, headers, body):
        content_type = (headers.get("Content-Type", "")
                        if headers is not None else "")
        is_json = "application/json" in content_type.lower()
        if not 200 <= status < 300 or is_json:
            try:
                TelegramAPI._parse(body)
            except TelegramError as error:
                if not 200 <= status < 300:
                    raise TelegramError(
                        f"File download failed (HTTP {status}): "
                        f"{error.description}",
                        error.error_code,
                        error.response,
                    ) from error
                raise
            raise TelegramError(
                f"Unexpected JSON response while downloading file "
                f"(HTTP {status})"
            )

    def stream_file(self, file_path, chunk_size=64 * 1024):
        if (not isinstance(chunk_size, int) or isinstance(chunk_size, bool)
                or chunk_size <= 0):
            raise ValidationError("chunk_size must be a positive integer")
        if not isinstance(file_path, str) or not file_path:
            raise ValidationError("file_path must be a non-empty string")
        url = f"{self.file_url}/{file_path}"
        if self._active_backend == "requests":
            try:
                response = self._requests_session.get(
                    url, stream=True, timeout=(self.connect_timeout, self.timeout)
                )
                try:
                    if not 200 <= response.status_code < 300 or (
                        "application/json" in response.headers.get(
                            "Content-Type", ""
                        ).lower()
                    ):
                        self._check_file_response(
                            response.status_code, response.headers,
                            response.content,
                        )
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        if chunk:
                            yield chunk
                finally:
                    response.close()
            except requests.RequestException as e:
                raise TelegramError(f"HTTP error: {e}") from e
            return
        try:
            response = self._http.request("GET", url, preload_content=False)
        except urllib3.exceptions.HTTPError as e:
            if self._requested_backend != "auto" or requests is None:
                raise TelegramError(f"HTTP error: {e}") from e
            log.warning("urllib3 download failed; switching to requests: %s", e)
            self._activate_requests()
            yield from self.stream_file(file_path, chunk_size)
            return
        try:
            status = getattr(response, "status", 200)
            headers = getattr(response, "headers", {})
            content_type = headers.get("Content-Type", "")
            if not 200 <= status < 300 or "application/json" in content_type.lower():
                body = response.read()
                self._check_file_response(status, headers, body)
                return
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                yield chunk
        finally:
            response.release_conn()

    def close(self):
        if self._http is not None:
            self._http.clear()
        if self._requests_session is not None:
            self._requests_session.close()

    @staticmethod
    def _parse(raw):
        try:
            payload = json.loads(raw)
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
            # repr() also handles None and other non-sliceable invalid inputs.
            raise TelegramError(
                f"Invalid JSON from Telegram: {repr(raw)[:200]}"
            )
        if not isinstance(payload, dict):
            raise TelegramError(
                "Invalid JSON from Telegram: expected an object response"
            )
        if not payload.get("ok"):
            raise TelegramError(payload.get("description", "Unknown error"),
                                payload.get("error_code"), payload)
        if "result" not in payload:
            raise TelegramError(
                "Invalid JSON from Telegram: missing result field", response=payload
            )
        return payload["result"]

    @staticmethod
    def _build_multipart(files, params):
        fields = {}
        for k, v in params.items():
            if v is None:
                continue
            if isinstance(v, (dict, list)):
                fields[k] = json.dumps(v, ensure_ascii=False)
            elif isinstance(v, bool):
                fields[k] = "true" if v else "false"
            else:
                fields[k] = str(v)
        for k, v in files.items():
            if hasattr(v, "read"):
                # Read incrementally and stop after one byte beyond the
                # limit; short reads must not silently truncate the upload.
                chunks = []
                total = 0
                while total <= MAX_UPLOAD_BYTES:
                    part = v.read(min(64 * 1024, MAX_UPLOAD_BYTES + 1 - total))
                    if not part:
                        break
                    if isinstance(part, str):
                        part = part.encode()
                    chunks.append(part)
                    total += len(part)
                if total > MAX_UPLOAD_BYTES:
                    raise SecurityError(f"File too large: more than {MAX_UPLOAD_BYTES} bytes")
                data = b"".join(chunks)
                fields[k] = (safe_filename(getattr(v, "name", k)), data,
                              "application/octet-stream")
            elif isinstance(v, (bytes, bytearray)):
                if len(v) > MAX_UPLOAD_BYTES:
                    raise SecurityError(f"File too large: {len(v)} bytes")
                fields[k] = (f"{safe_filename(k)}.bin", bytes(v),
                              "application/octet-stream")
            elif isinstance(v, str) and v.startswith("https://"):
                fields[k] = v
            elif isinstance(v, str) and v.startswith("http://"):
                raise SecurityError("Only HTTPS URLs allowed")
            else:
                raise SecurityError(f"Unsupported file for {k!r}: {type(v).__name__}")
        return fields
