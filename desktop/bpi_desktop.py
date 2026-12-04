"""Business Proof Intelligence - native Windows desktop entry point.

The React UI is unchanged: this launcher boots the local FastAPI engine on a
private loopback port and presents it inside a Microsoft Edge WebView2 window,
so the application behaves like a normal desktop program (single instance,
native frame, splash screen, taskbar identity) while remaining fully offline.

The packaged build is intentionally self-contained.  User data lives beside the
executable in portable mode, or in %LOCALAPPDATA%\\Business Proof Intelligence
for the installed build.
"""
from __future__ import annotations

import ctypes
import json
import os
import socket
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

APP_NAME = "Business Proof Intelligence"
APP_VERSION = "1.0.0"
MUTEX_NAME = "Local\\BusinessProofIntelligence.Desktop.Singleton"
WINDOW_TITLE = APP_NAME


def _paths() -> tuple[Path, Path]:
    """Return (writable data root, bundled resource root)."""
    if getattr(sys, "frozen", False):
        executable_dir = Path(sys.executable).resolve().parent
        bundle_root = Path(getattr(sys, "_MEIPASS", executable_dir))
        if (executable_dir / "portable.flag").exists():
            return executable_dir, bundle_root
        local_app_data = os.environ.get("LOCALAPPDATA", str(executable_dir))
        return Path(local_app_data) / "Business Proof Intelligence", bundle_root
    repository = Path(__file__).resolve().parents[1]
    return repository, repository


DATA_ROOT, BUNDLE_ROOT = _paths()
LOG_DIR = DATA_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
DESKTOP_LOG = LOG_DIR / "desktop.log"


def _redirect_standard_streams() -> None:
    """A windowed executable has no console; keep every traceback on disk."""
    try:
        stream = open(DESKTOP_LOG, "a", encoding="utf-8", buffering=1)
    except OSError:
        return
    sys.stdout = stream  # type: ignore[assignment]
    sys.stderr = stream  # type: ignore[assignment]


def _prepare_environment() -> None:
    os.environ.setdefault("BPI_DATA_DIR", str(DATA_ROOT))
    os.environ.setdefault("BPI_HOST", "127.0.0.1")
    os.environ.setdefault("BPI_DISABLE_WORKER", "0")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    os.environ.setdefault("PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK", "True")
    # This edition ships Tesseract only.  A default of "tesseract" keeps the
    # interface honest instead of showing an unavailable PaddleOCR engine.
    os.environ.setdefault("BPI_OCR_ENGINE", "tesseract")
    tesseract = BUNDLE_ROOT / "tools" / "tesseract"
    if tesseract.exists():
        os.environ.setdefault("BPI_TESSERACT_CMD", str(tesseract / "tesseract.exe"))
        tessdata = tesseract / "tessdata"
        if tessdata.exists():
            os.environ.setdefault("TESSDATA_PREFIX", str(tessdata))
        os.environ["PATH"] = f"{tesseract}{os.pathsep}{os.environ.get('PATH', '')}"


def _show_native_error(message: str) -> None:
    try:
        ctypes.windll.user32.MessageBoxW(None, message, APP_NAME, 0x10)
    except Exception:
        pass


def _write_crash(context: str, exc: BaseException) -> None:
    try:
        with open(DESKTOP_LOG, "a", encoding="utf-8") as handle:
            handle.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] {context}\n")
            handle.write("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
            handle.write("\n")
    except OSError:
        pass


def _acquire_single_instance() -> tuple[bool, object | None]:
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    already_running = kernel32.GetLastError() == 183  # ERROR_ALREADY_EXISTS
    if already_running:
        if handle:
            kernel32.CloseHandle(handle)
        _focus_existing_window()
        return False, None
    return True, handle


def _focus_existing_window() -> None:
    """Bring the existing desktop window forward instead of spawning a second copy."""
    user32 = ctypes.windll.user32
    found: list[int] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)  # type: ignore[misc]
    def _callback(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if not length:
            return True
        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)
        if buffer.value == WINDOW_TITLE:
            found.append(hwnd)
            return False
        return True

    try:
        user32.EnumWindows(_callback, 0)
    except Exception:
        pass
    if found:
        hwnd = found[0]
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
        return
    _show_native_error(
        "Business Proof Intelligence is already running.\n\n"
        "Look for its window on the taskbar."
    )


def _present_window() -> None:
    """Make sure the window is visible and focused.

    A program started from a hidden console or a scheduled task can inherit a
    minimised show state from its parent.  Users who double-click the icon
    should always get a normal, foreground window.
    """
    user32 = ctypes.windll.user32
    found: list[int] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)  # type: ignore[misc]
    def _callback(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if not length:
            return True
        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)
        if buffer.value == WINDOW_TITLE:
            found.append(hwnd)
            return False
        return True

    try:
        user32.EnumWindows(_callback, 0)
        for hwnd in found:
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            user32.ShowWindow(hwnd, 5)  # SW_SHOW
            user32.SetForegroundWindow(hwnd)
    except Exception:
        pass


def _available_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _screen_size() -> tuple[int, int]:
    user32 = ctypes.windll.user32
    return int(user32.GetSystemMetrics(0)), int(user32.GetSystemMetrics(1))


def _read_splash() -> str:
    for candidate in (
        BUNDLE_ROOT / "desktop" / "splash.html",
        Path(__file__).resolve().parent / "splash.html",
    ):
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    return (
        "<html><body style='background:#070d18;color:#e6eefb;font-family:Segoe UI;"
        "display:grid;place-items:center;height:100vh'><h2>Business Proof Intelligence</h2></body></html>"
    )


def _wait_for_server(base_url: str, timeout: float = 90.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{base_url}/api/health", timeout=1.5) as response:
                if response.status == 200:
                    return True
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            pass
        time.sleep(0.25)
    return False


class DesktopApi:
    """Small bridge exposed to the splash page only."""

    def open_logs(self) -> None:
        try:
            os.startfile(str(LOG_DIR))  # type: ignore[attr-defined]
        except OSError:
            pass

    def open_data_folder(self) -> None:
        try:
            os.startfile(str(DATA_ROOT))  # type: ignore[attr-defined]
        except OSError:
            pass

    def quit(self) -> None:
        try:
            import webview

            for window in webview.windows:
                window.destroy()
        except Exception:
            os._exit(0)


def main() -> int:
    _redirect_standard_streams()
    _prepare_environment()

    ok, mutex_handle = _acquire_single_instance()
    if not ok:
        return 0

    try:
        import webview
        import uvicorn

        from app.core.logging import configure_logging
        from app.main import app

        configure_logging()

        port_override = os.environ.get("BPI_DESKTOP_PORT", "0")
        try:
            port = int(port_override) or _available_port()
        except ValueError:
            port = _available_port()
        base_url = f"http://127.0.0.1:{port}"
        try:
            (DATA_ROOT / "instance.json").write_text(
                json.dumps({"pid": os.getpid(), "port": port, "url": base_url}),
                encoding="utf-8",
            )
        except OSError:
            pass
        server = uvicorn.Server(
            uvicorn.Config(
                app,
                host="127.0.0.1",
                port=port,
                log_level="info",
                access_log=False,
                log_config=None,
                reload=False,
            )
        )
        server_thread = threading.Thread(
            target=server.run, name="bpi-api", daemon=True
        )
        server_thread.start()

        screen_width, screen_height = _screen_size()
        width = max(1100, min(1480, screen_width - 80))
        height = max(720, min(940, screen_height - 110))

        icon_path = BUNDLE_ROOT / "desktop" / "assets" / "bpi.ico"
        window = webview.create_window(
            WINDOW_TITLE,
            html=_read_splash(),
            width=width,
            height=height,
            min_size=(1080, 680),
            background_color="#070d18",
            text_select=True,
            zoomable=True,
            js_api=DesktopApi(),
        )

        def _log_loaded() -> None:
            try:
                loaded_url = window.get_current_url() or ""
            except Exception:
                loaded_url = ""
            try:
                with open(DESKTOP_LOG, "a", encoding="utf-8") as handle:
                    handle.write(
                        f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] window loaded: {loaded_url}\n"
                    )
            except OSError:
                pass
            if loaded_url.startswith(base_url):
                _present_window()

        window.events.loaded += _log_loaded

        def _boot_splash() -> None:
            _present_window()
            try:
                window.evaluate_js(
                    "window.bpiSplash && window.bpiSplash('Starting the private OCR engine…', 42)"
                )
            except Exception:
                pass
            if not _wait_for_server(base_url):
                _show_error_splash(window, base_url)
                return
            try:
                window.evaluate_js(
                    "window.bpiSplash && window.bpiSplash('Opening your workspace…', 94)"
                )
                time.sleep(0.55)
                window.evaluate_js(
                    "window.bpiSplash && window.bpiSplash('Ready', 100)"
                )
                time.sleep(0.22)
            except Exception:
                pass
            try:
                window.load_url(f"{base_url}/")
            except Exception as exc:
                _write_crash("Unable to open workspace", exc)
                _show_error_splash(window, base_url)

        webview.start(
            _boot_splash,
            (),
            gui="edgechromium",
            debug=False,
            private_mode=False,
            storage_path=str(DATA_ROOT / "webview"),
        )

        server.should_exit = True
        server_thread.join(timeout=8)
        try:
            (DATA_ROOT / "instance.json").unlink(missing_ok=True)
        except OSError:
            pass
        return 0
    except BaseException as exc:  # noqa: BLE001 - last-resort desktop guard
        _write_crash("Desktop startup failed", exc)
        _show_native_error(
            "Business Proof Intelligence could not start.\n\n"
            f"{exc}\n\nDetails: {DESKTOP_LOG}"
        )
        return 1
    finally:
        if mutex_handle:
            try:
                ctypes.windll.kernel32.CloseHandle(mutex_handle)
            except Exception:
                pass


def _show_error_splash(window, base_url: str) -> None:
    payload = json.dumps(
        {
            "log": str(DESKTOP_LOG),
            "data": str(DATA_ROOT),
            "url": base_url,
        }
    )
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;min-height:100vh;background:radial-gradient(circle at 30% 0%,#12263f,#070d18 60%);
color:#e6eefb;font-family:'Segoe UI',system-ui,sans-serif;display:grid;place-items:center}}
.panel{{max-width:560px;padding:36px;border:1px solid #2a3d5c;border-radius:16px;
background:#0f1b2d;box-shadow:0 24px 60px rgba(0,0,0,.45)}}
h1{{font-size:20px;margin:0 0 8px}}p{{color:#8ea3c2;line-height:1.6;font-size:13px}}
code{{display:block;background:#0a1424;border:1px solid #1e3350;border-radius:8px;padding:10px;
font-size:11px;color:#8ea3c2;word-break:break-all;margin:14px 0}}
button{{margin:6px 8px 0 0;padding:9px 14px;border-radius:8px;border:1px solid #2a3d5c;
background:#132238;color:#e6eefb;font:inherit;cursor:pointer}}button:hover{{border-color:#38bdf8}}
</style></head><body><div class="panel">
<h1>Workspace could not start</h1>
<p>The local engine did not answer in time. Your evidence is safe. Close any stale
BPI process, then try again. Diagnostic details have been written to the log below.</p>
<code id="log"></code>
<button onclick="pywebview.api.open_logs()">Open log folder</button>
<button onclick="pywebview.api.open_data_folder()">Open data folder</button>
<button onclick="pywebview.api.quit()">Close</button>
</div><script>
const d={payload};document.getElementById('log').textContent=d.log;
console.error('BPI startup failed',d);
</script></body></html>"""
    try:
        window.load_html(html)
    except Exception:
        _show_native_error(
            "Business Proof Intelligence could not start.\n\n"
            f"Details: {DESKTOP_LOG}"
        )


if __name__ == "__main__":
    raise SystemExit(main())
