"""Cài một lần: python3 scripts/setup.py. Tất cả nằm trong ~/.mantomo (đổi bằng biến MANTOMO_TOOLS), không đụng tới máy.
Gồm Python riêng, bộ nhận dạng tiếng Việt để dò mốc từng chữ, và Blender. Chạy lại thì chỉ tải phần còn thiếu."""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path(os.environ.get("MANTOMO_TOOLS", Path.home() / ".mantomo"))
PYTHON = TOOLS / "venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
EAR = TOOLS / "ear"
EAR_SITE = "https://huggingface.co/XDcobra/wav2vec2-large-xlsr-53-vietnamese-ONNX/resolve/3813586cd6ea90f063d0f06a699dc42121d62fe0/"
EAR_FILES = ("vocab.json", "onnx/model_int8.onnx")
SITE = "https://download.blender.org/release/Blender5.2/blender-5.2.6-"
BLENDER = {"darwin": ("macos-arm64.dmg", "443a85db32d012141f7420a656f6eea6199a93e29fa32d306de087bb4b48abde", "Blender.app/Contents/MacOS/Blender"),
           "linux": ("linux-x64.tar.xz", "cb46b4a3f2cb033e4a1813d024ca5b184bd8738194e5aca8e6d313cd8a4cde4e", "blender"),
           "win32": ("windows-x64.zip", "005457c5228eb777adadc3587a8d8eef864cac730b92001f6cffd1918c1f033e", "blender.exe")}

if sys.platform == "win32":     # console Windows mặc định không in được tiếng Việt
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")


def blender():
    return TOOLS / "blender" / BLENDER[sys.platform][2]


SAND3D_VERSION = "1.8.0"


def blender_python():
    """Python bundled with Blender, where bpy and Sand3d must live together."""
    name = "python.exe" if sys.platform == "win32" else "python3.13"
    return TOOLS / "blender" / "5.2" / "python" / "bin" / name


def environment():
    """Trên Mac dùng chứng chỉ của hệ thống để chạy được sau proxy công ty."""
    env = {**os.environ, "PYTHONUTF8": "1"}
    if sys.platform != "win32":
        env["PATH"] = f"{env['PATH']}:/opt/homebrew/bin:/usr/local/bin"
    if (TOOLS / "ca.pem").is_file():
        env.update({k: str(TOOLS / "ca.pem") for k in ("SSL_CERT_FILE", "PIP_CERT", "CURL_CA_BUNDLE")})
    return env


def certificates():
    if sys.platform == "darwin":
        with open(TOOLS / "ca.pem", "w") as f:
            subprocess.run(["security", "find-certificate", "-a", "-p", "/Library/Keychains/System.keychain", "/System/Library/Keychains/SystemRootCertificates.keychain"], stdout=f, check=True)


def download(url, path, env):
    """Tải tiếp được khi đứt mạng; chỉ đổi sang tên thật khi đã đủ."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    subprocess.run(["curl", "-fL", "--retry", "5", "-C", "-", "-o", str(part), url], check=True, env=env)
    part.rename(path)


def install_python(env):
    if not PYTHON.is_file():
        subprocess.run([sys.executable, "-m", "venv", str(TOOLS / "venv")], check=True)
    subprocess.run([str(PYTHON), "-m", "pip", "install", "-q", "--only-binary", ":all:", "-r", str(ROOT / "requirements.txt")], check=True, env=env)
    for name in EAR_FILES:
        if not (EAR / name).is_file():
            download(EAR_SITE + name, EAR / name, env)


def install_blender(env):
    if blender().is_file():
        return
    name, sha, _ = BLENDER[sys.platform]
    home, pack = TOOLS / "blender", TOOLS / name
    download(SITE + name, pack, env)
    if hashlib.file_digest(open(pack, "rb"), "sha256").hexdigest() != sha:
        pack.unlink()
        sys.exit("Blender tải về bị hỏng, chạy lại lệnh này")
    shutil.rmtree(home, ignore_errors=True)
    home.mkdir()
    if name.endswith(".dmg"):
        with tempfile.TemporaryDirectory() as disk:
            subprocess.run(["hdiutil", "attach", "-quiet", "-nobrowse", "-readonly", "-mountpoint", disk, str(pack)], check=True)
            try:
                subprocess.run(["ditto", f"{disk}/Blender.app", str(home / "Blender.app")], check=True)
            finally:
                subprocess.run(["hdiutil", "detach", "-quiet", "-force", disk], check=False)
    else:
        subprocess.run(["tar", "-xf", str(pack), "-C", str(home), "--strip-components", "1"], check=True)
    pack.unlink()


def install_sand3d(env):
    """Install the optional structural modeller into Blender's Python."""
    py = blender_python()
    marker = py.parent.parent / "Lib" / "site-packages" / "sand3d" / "__init__.py"
    if marker.is_file():
        return
    if not py.is_file():
        sys.exit(f"không tìm thấy Python của Blender: {py}")
    subprocess.run([str(py), "-m", "pip", "install", "--disable-pip-version-check", "--no-input", "-q", f"sand3d=={SAND3D_VERSION}"], check=True, env=env)


if __name__ == "__main__":
    if sys.platform not in BLENDER or sys.version_info < (3, 11):
        sys.exit("cần macOS (Apple Silicon), Linux x64 hoặc Windows x64, và Python 3.11 trở lên")
    if not shutil.which("ffmpeg", path=environment()["PATH"]):
        sys.exit("cần ffmpeg: brew install ffmpeg, sudo apt install ffmpeg, hoặc winget install Gyan.FFmpeg")
    TOOLS.mkdir(parents=True, exist_ok=True)
    certificates()
    print("1/2 Python và bộ nhận dạng tiếng Việt...", flush=True)
    install_python(environment())
    print("2/2 Blender (khoảng 400 MB)...", flush=True)
    install_blender(environment())
    print("3/3 Sand3d (structural modelling)...", flush=True)
    install_sand3d(environment())
    print("xong:", TOOLS)
