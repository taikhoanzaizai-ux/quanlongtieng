"""Download and install versioned Windows packages from the project's GitHub Releases."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen
import zipfile

REPO = "taikhoanzaizai-ux/quanlongtieng"
ASSET = "Quan-Auto-Long-Tieng-Windows.zip"
LAUNCHER = "Quân Auto Lồng Tiếng.exe"
RESTART_CODE = 42
MAX_BYTES = 64 * 1024 * 1024
ROOT_FILES = {LAUNCHER, "HUONG_DAN.md", "VERSION", "Quân Auto Lồng Tiếng.cmd",
              "Cài Nhận Diện Người Nói.cmd", "CAI_AI_KICH_BAN.bat",
              "CAP_NHAT_THU_VIEN.bat", "KIEM_TRA_LOI.bat", "SUA_KHOI_DONG.bat"}
MANAGED = {"engine": {".py", ".txt", ".json"}, "dist": {".html", ".js", ".css", ".json", ".ico", ".mp4"}}
REQUIRED = {LAUNCHER, "VERSION", "dist/index.html", "engine/bootstrap.py", "engine/server.py", "engine/updater.py"}


def version_key(value):
    match = re.fullmatch(r"v?(\d{1,5})\.(\d{1,5})\.(\d{1,5})", value)
    if not match:
        raise ValueError("Phiên bản GitHub không hợp lệ.")
    return tuple(map(int, match.groups()))


def installed_version(root):
    return (root / "VERSION").read_text(encoding="utf-8").strip()


def release_manifest(current):
    request = Request(f"https://github.com/{REPO}/releases/latest/download/windows-update.json",
                      headers={"User-Agent": "Quan-Auto-Long-Tieng"})
    with urlopen(request, timeout=20) as response:
        payload = response.read(4097)
    if len(payload) > 4096:
        raise ValueError("Thông tin bản cập nhật vượt giới hạn.")
    release = json.loads(payload)
    version = release["version"]
    if version_key(version) <= version_key(current):
        return None
    digest, size = release["digest"], release["size"]
    if not re.fullmatch(r"[a-f0-9]{64}", digest) or type(size) is not int or not 0 < size <= MAX_BYTES:
        raise ValueError("Thông tin SHA-256 hoặc kích thước bản cập nhật không hợp lệ.")
    tag = "v" + version.removeprefix("v")
    url = f"https://github.com/{REPO}/releases/download/{quote(tag, safe='')}/{ASSET}"
    return {"version": tag[1:], "url": url, "digest": digest, "size": size}


def latest_release(current):
    try:
        return release_manifest(current)
    except HTTPError as error:
        if error.code != 404:
            raise
    return latest_release_api(current)


def latest_release_api(current):
    request = Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                      headers={"Accept": "application/vnd.github+json", "User-Agent": "Quan-Auto-Long-Tieng"})
    try:
        with urlopen(request, timeout=20) as response:
            release = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            return None
        raise
    tag = release["tag_name"]
    if version_key(tag) <= version_key(current):
        return None
    expected_url = f"https://github.com/{REPO}/releases/download/{quote(tag, safe='')}/{ASSET}"
    for asset in release["assets"]:
        digest = asset.get("digest") or ""
        if (asset["name"] == ASSET and asset["browser_download_url"] == expected_url
                and re.fullmatch(r"sha256:[a-f0-9]{64}", digest)
                and 0 < asset["size"] <= MAX_BYTES):
            return {"version": tag.removeprefix("v"), "url": expected_url,
                    "digest": digest[7:], "size": asset["size"]}
    raise ValueError("Bản phát hành thiếu gói Windows có mã kiểm tra SHA-256.")


def allowed(name):
    if not re.fullmatch(r"[\w .()/+-]+", name):
        return False
    parts = name.split("/")
    if any(not part or part in {".", ".."} or part.rstrip(" .") != part
           or part.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"{key}{n}" for key in ("COM", "LPT") for n in range(10))}
           for part in parts):
        return False
    return name in ROOT_FILES or (
        len(parts) == 2 and parts[0] in MANAGED and PurePosixPath(name).suffix in MANAGED[parts[0]]
    )


def unpack(archive, stage, version):
    names = set()
    seen = set()
    with zipfile.ZipFile(archive) as bundle:
        entries = bundle.infolist()
        if len(entries) > 500 or sum(entry.file_size for entry in entries) > MAX_BYTES:
            raise ValueError("Gói cập nhật vượt giới hạn.")
        for entry in entries:
            name = entry.filename
            if not allowed(name) or name.casefold() in seen:
                raise ValueError(f"Tệp không hợp lệ trong gói cập nhật: {name}")
            seen.add(name.casefold())
            names.add(name)
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(entry) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output)
    if not REQUIRED <= names or installed_version(stage) != version:
        raise ValueError("Gói cập nhật thiếu tệp hoặc sai phiên bản.")
    if (stage / LAUNCHER).read_bytes()[:2] != b"MZ":
        raise ValueError("Tệp khởi chạy Windows không hợp lệ.")


def prepare(root, release):
    updates = root / "runtime" / "updates"
    updates.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=updates) as temporary:
        work = Path(temporary)
        archive = work / ASSET
        sha = hashlib.sha256()
        size = 0
        request = Request(release["url"], headers={"User-Agent": "Quan-Auto-Long-Tieng"})
        with urlopen(request, timeout=30) as response, archive.open("wb") as output:
            while block := response.read(128 * 1024):
                size += len(block)
                if size > release["size"]:
                    raise ValueError("Gói cập nhật lớn hơn kích thước đã công bố.")
                sha.update(block)
                output.write(block)
        if size != release["size"] or sha.hexdigest() != release["digest"]:
            raise ValueError("Gói tải về không khớp mã kiểm tra SHA-256.")
        stage = work / "stage"
        unpack(archive, stage, release["version"])
        destination = updates / "pending"
        old_stage = work / "previous"
        if destination.exists():
            destination.rename(old_stage)
        try:
            stage.rename(destination)
        except OSError:
            if old_stage.exists():
                old_stage.rename(destination)
            raise


def install(root, stage, launch):
    files = sorted((p for p in stage.rglob("*") if p.is_file()), key=lambda p: p.name == "VERSION")
    if not files or not REQUIRED <= {p.relative_to(stage).as_posix() for p in files}:
        raise ValueError("Không tìm thấy gói cập nhật đã chuẩn bị.")
    changed = []
    with tempfile.TemporaryDirectory(dir=stage.parent) as temporary:
        backup_root = Path(temporary)
        try:
            for source in files:
                relative = source.relative_to(stage)
                if not allowed(relative.as_posix()):
                    raise ValueError(f"Tệp không hợp lệ: {relative}")
                destination = root / relative
                if not destination.resolve().is_relative_to(root.resolve()):
                    raise ValueError(f"Đường dẫn vượt thư mục chương trình: {relative}")
                destination.parent.mkdir(parents=True, exist_ok=True)
                backup = None
                if destination.exists():
                    backup = backup_root / "old" / relative
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(destination, backup)
                replacement = backup_root / "new-file"
                shutil.copy2(source, replacement)
                os.replace(replacement, destination)
                changed.append((destination, backup))
            launch()
        except BaseException:
            for destination, backup in reversed(changed):
                if backup is None:
                    destination.unlink(missing_ok=True)
                else:
                    os.replace(backup, destination)
            raise


def wait_for_launcher(pid):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.WaitForSingleObject.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
    kernel.CloseHandle.argtypes = (ctypes.c_void_p,)
    handle = kernel.OpenProcess(0x00100000, False, pid)
    if not handle:
        if ctypes.get_last_error() == 87:
            return
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if kernel.WaitForSingleObject(handle, 30000) != 0:
            raise RuntimeError("Phần mềm chưa đóng trong thời gian chờ.")
    finally:
        kernel.CloseHandle(handle)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher-pid", type=int, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    wait_for_launcher(args.launcher_pid)
    stage = root / "runtime" / "updates" / "pending"

    def launch():
        subprocess.Popen([str(root / LAUNCHER)], cwd=root, close_fds=True)

    result = root / "runtime" / "updates" / "result.json"
    try:
        install(root, stage, launch)
    except Exception as error:
        result.write_text(json.dumps({"error": str(error)}, ensure_ascii=False), encoding="utf-8")
        launch()
        return 1
    shutil.rmtree(stage, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
