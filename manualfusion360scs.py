import adsk.core
import sys
import os
import traceback
import importlib.util
import types
import urllib.parse


def _mount_scs(contents_path: str) -> str:
    """
    Create synthetic package root _scs_mount with subpackage _scs_mount.lib pointing
    at SendCutSend.bundle\\Contents\\lib so relative imports work.
    """
    lib_dir = os.path.join(contents_path, "lib")
    if not os.path.isdir(lib_dir):
        raise ImportError(f"SendCutSend lib folder not found:\n{lib_dir}")

    # Ensure Contents is available for imports like "import config"
    if contents_path not in sys.path:
        sys.path.insert(0, contents_path)

    root = "_scs_mount"

    pkg_root = types.ModuleType(root)
    pkg_root.__path__ = [contents_path]
    sys.modules[root] = pkg_root

    pkg_lib = types.ModuleType(f"{root}.lib")
    pkg_lib.__path__ = [lib_dir]
    sys.modules[f"{root}.lib"] = pkg_lib

    return root


def _load_api_handler(contents_path: str):
    """
    Force-load lib\\commands\\api_handler.py as _scs_mount.lib.commands.api_handler
    with proper package context, so its internal relative imports resolve.
    """
    root = _mount_scs(contents_path)

    api_path = os.path.join(contents_path, "lib", "commands", "api_handler.py")
    if not os.path.exists(api_path):
        raise ImportError(f"api_handler.py not found:\n{api_path}")

    commands_dir = os.path.join(contents_path, "lib", "commands")
    if not os.path.isdir(commands_dir):
        raise ImportError(f"commands folder not found:\n{commands_dir}")

    # Create commands package placeholder
    pkg_cmd = types.ModuleType(f"{root}.lib.commands")
    pkg_cmd.__path__ = [commands_dir]
    sys.modules[f"{root}.lib.commands"] = pkg_cmd

    full_name = f"{root}.lib.commands.api_handler"
    spec = importlib.util.spec_from_file_location(full_name, api_path)
    mod = importlib.util.module_from_spec(spec)

    # Critical: package context must be "...lib.commands"
    mod.__package__ = f"{root}.lib.commands"
    sys.modules[full_name] = mod
    spec.loader.exec_module(mod)

    return mod


def _extract_code_or_id(any_url: str) -> str:
    if not any_url:
        return ""

    parsed = urllib.parse.urlparse(any_url)
    qs = urllib.parse.parse_qs(parsed.query)

    # Standard OAuth callback
    if "code" in qs and qs["code"]:
        return qs["code"][0]

    # Fusion callback variant
    if "id" in qs and qs["id"]:
        return qs["id"][0]

    for token in ("&code=", "?code=", "&id=", "?id="):
        if token in any_url:
            return any_url.split(token, 1)[1].split("&", 1)[0]

    return ""


def _input_text(ui, prompt, title, default_value=""):
    r = ui.inputBox(prompt, title, default_value)

    if not isinstance(r, (list, tuple)) or len(r) < 2:
        return False, ""

    a, b = r[0], r[1]

    # (text, cancelled_bool)
    if isinstance(a, str) and isinstance(b, bool):
        return (not b), a

    # (ok_bool, text)
    if isinstance(a, bool) and isinstance(b, str):
        return a, b

    # fallback: choose any string
    if isinstance(a, str):
        return True, a
    if isinstance(b, str):
        return True, b

    return False, ""


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        contents_path = os.path.join(
            os.getenv("APPDATA"),
            "Autodesk",
            "ApplicationPlugins",
            "SendCutSend.bundle",
            "Contents",
        )

        if not os.path.exists(contents_path):
            ui.messageBox(f"SendCutSend bundle not found:\n\n{contents_path}", "Error")
            return

        # Load api_handler
        try:
            api_handler = _load_api_handler(contents_path)
        except Exception:
            ui.messageBox("Import/load failed:\n\n" + traceback.format_exc(), "Import Error")
            return

        # Get authorize URL (sets up PKCE verifier/challenge internally)
        try:
            auth_url = api_handler.auth_url()
        except Exception:
            ui.messageBox("auth_url() failed:\n\n" + traceback.format_exc(), "Error")
            return

        ui.messageBox(
            "STEP 1:\n\n"
            "Open this URL in your browser, log in, and click AUTHORIZE:\n\n"
            f"{auth_url}\n\n"
            "After authorizing, copy the URL you land on (it must contain code= or id=).\n\n"
            "Click OK to paste it.",
            "SendCutSend Manual Authorization",
        )

        ok, callback_url = _input_text(
            ui,
            "Paste the FULL callback URL here (https://...code= OR fusion360://...id=):",
            "Step 2: Paste Callback URL",
            "",
        )
        if not ok:
            return

        callback_url = (callback_url or "").strip()
        code = _extract_code_or_id(callback_url)

        if not code:
            ui.messageBox(
                "No code= or id= found in what you pasted.\n\n"
                "Paste the *redirect URL after clicking Authorize*, not the original authorize link.\n\n"
                f"You pasted:\n{callback_url}",
                "Missing Code",
            )
            return

        # Exchange code for token and store it (this is what the add-in does)
        try:
            api_handler.get_access_token(code)
        except Exception:
            ui.messageBox("Token exchange failed:\n\n" + traceback.format_exc(), "Token Error")
            return

        ui.messageBox(
            "SUCCESS!\n\n"
            "Tokens were obtained and stored.\n\n"
            "Close Fusion 360 completely and reopen it.\n"
            "Then open the SendCutSend add-in again.",
            "Authorization Complete",
        )

    except Exception:
        if ui:
            ui.messageBox("Unexpected failure:\n\n" + traceback.format_exc(), "Error")
        else:
            print(traceback.format_exc())
