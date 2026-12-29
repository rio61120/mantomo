"""Cài một lần: python3 scripts/setup.py. Tất cả nằm trong ~/.mantomo (đổi bằng biến MANTOMO_TOOLS), không đụng tới máy.
Gồm Python riêng cho giọng đọc, hai mô hình tiếng Việt và Blender. Chạy lại thì chỉ tải phần còn thiếu."""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path(os.environ.get("MANTOMO_TOOLS", Path.home() / ".mantomo"))
PYTHON = TOOLS / "venv" / "bin" / "python"
EAR = TOOLS / "ear"
MODELS = [("pnnbao-ump/VieNeu-TTS-v3-Turbo", "b5daee790bf7f94da74232259b4d8388dd2b80a7", ["*.json", "*.onnx", "onnx_update/*"], None),
          ("OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX", "ceff0d0749bfb3fa2d61149794ec6feef0d1e1ae", ["*"], None),
          ("XDcobra/wav2vec2-large-xlsr-53-vietnamese-ONNX", "3813586cd6ea90f063d0f06a699dc42121d62fe0", ["vocab.json", "onnx/model_int8.onnx"], EAR)]
SITE = "https://download.blender.org/release/Blender5.2/blender-5.2.6-"
BLENDER = {"darwin": ("macos-arm64.dmg", "443a85db32d012141f7420a656f6eea6199a93e29fa32d306de087bb4b48abde", "Blender.app/Contents/MacOS/Blender"),
           "linux": ("linux-x64.tar.xz", "cb46b4a3f2cb033e4a1813d024ca5b184bd8738194e5aca8e6d313cd8a4cde4e", "blender")}


def blender():
    return TOOLS / "blender" / BLENDER[sys.platform][2]


def environment():
    """Mô hình lấy từ thư mục riêng; trên Mac dùng chứng chỉ của hệ thống để chạy được sau proxy công ty."""
    env = {**os.environ, "HF_HOME": str(TOOLS / "models"), "PYTHONUTF8": "1", "PATH": f"{os.environ['PATH']}:/opt/homebrew/bin:/usr/local/bin"}
    if (TOOLS / "ca.pem").is_file():
        env.update({k: str(TOOLS / "ca.pem") for k in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "PIP_CERT", "CURL_CA_BUNDLE")})
    return env


def certificates():
    if sys.platform == "darwin":
        with open(TOOLS / "ca.pem", "w") as f:
            subprocess.run(["security", "find-certificate", "-a", "-p", "/Library/Keychains/System.keychain", "/System/Library/Keychains/SystemRootCertificates.keychain"], stdout=f, check=True)


def install_voice(env):
    if not PYTHON.is_file():
        subprocess.run([sys.executable, "-m", "venv", str(TOOLS / "venv")], check=True)
    subprocess.run([str(PYTHON), "-m", "pip", "install", "-q", "--only-binary", ":all:", "-r", str(ROOT / "requirements.txt")], check=True, env=env)
    for repo, revision, files, folder in MODELS:
        code = ("import sys; from huggingface_hub import snapshot_download; "
                "snapshot_download(sys.argv[1], revision=sys.argv[2], local_dir=sys.argv[3] or None, allow_patterns=sys.argv[4:])")
        subprocess.run([str(PYTHON), "-c", code, repo, revision, str(folder or ""), *files], check=True, env=env)
        if not folder:      # bộ đọc hỏi nhánh main; ghim nó vào đúng bản này
            ref = TOOLS / "models" / "hub" / f"models--{repo.replace('/', '--')}" / "refs" / "main"
            ref.parent.mkdir(parents=True, exist_ok=True)
            ref.write_text(revision)


def install_blender(env):
    if blender().is_file():
        return
    name, sha, _ = BLENDER[sys.platform]
    home, pack = TOOLS / "blender", TOOLS / name
    subprocess.run(["curl", "-fL", "--retry", "5", "-C", "-", "-o", str(pack), SITE + name], check=True, env=env)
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


if __name__ == "__main__":
    if sys.platform not in BLENDER or sys.version_info < (3, 11):
        sys.exit("cần macOS (Apple Silicon) hoặc Linux x64, và Python 3.11 trở lên")
    if not shutil.which("ffmpeg", path=environment()["PATH"]):
        sys.exit("cần ffmpeg: brew install ffmpeg, hoặc sudo apt install ffmpeg")
    TOOLS.mkdir(parents=True, exist_ok=True)
    certificates()
    print("1/2 giọng đọc (khoảng 1,8 GB)...", flush=True)
    install_voice(environment())
    print("2/2 Blender (khoảng 400 MB)...", flush=True)
    install_blender(environment())
    print("xong:", TOOLS)
