"""Receive a VoxGo patch handoff. Probe branches can only verify files."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

REPO = "zxbb1190/VoxGo-patches"
PATCH_RELEASE_NOTES = """**下载 VoxGo 完整安装包**　[前往官网](https://voxgo.cn/#download) · [前往 GitHub 主仓库下载最新版](https://github.com/zxbb1190/VoxGo_game_voice_trans/releases/latest)

本页仅供 VoxGo 客户端自动更新使用。**请勿手动下载或解压下方的补丁文件。**

已安装 VoxGo？打开 **设置 → 关于 → 检查更新**，按提示操作即可。

---

**Download VoxGo** from the [official website](https://voxgo.cn/en/#download) or the [main GitHub repository](https://github.com/zxbb1190/VoxGo_game_voice_trans/releases/latest).

The files below are for automatic updates only. Do not install them manually. In VoxGo, open **Settings → About → Check for updates**."""
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"
EDITION = r"(?:lite|full|full-cuda)"
INVENTORY = rf"{EDITION}-r[1-9][0-9]{{0,5}}\.inventory\.json"
ZIP = r"[a-f0-9]{64}\.zip"


def assemble(root, destination):
    request = json.loads((root / "request.json").read_bytes())
    tag, assets = request["tag"], request["assets"]
    product = re.fullmatch(rf"v({VERSION})", tag)
    revision = re.fullmatch(rf"patch-v({VERSION})-r[1-9][0-9]{{0,5}}", tag)
    if not (product or revision) or tuple(map(int, (product or revision)[1].split("."))) <= (0, 7, 1):
        raise ValueError("Unexpected destination tag")
    json_name = rf"patch-{VERSION}-{INVENTORY}" if product else rf"{EDITION}\.json|{INVENTORY}"
    if not any(re.fullmatch(ZIP, name) for name in assets):
        raise ValueError("Missing patch payload")
    if not any(re.fullmatch(json_name, name) for name in assets):
        raise ValueError("Missing patch metadata")
    destination.mkdir()
    for name, info in assets.items():
        if not re.fullmatch(f"{ZIP}|{json_name}", name):
            raise ValueError("Invalid asset name")
        digest = hashlib.sha256()
        if type(info["parts"]) is not int or not 1 <= info["parts"] <= 11:
            raise ValueError("Invalid chunk count")
        with (destination / name).open("xb") as output:
            for part in range(info["parts"]):
                path = root / f"{name}.{part}"
                if path.is_symlink():
                    raise ValueError("Unexpected symlink")
                block = path.read_bytes()
                digest.update(block)
                output.write(block)
        if digest.hexdigest() != info["sha256"] or (name.endswith(".zip") and name != digest.hexdigest() + ".zip"):
            raise ValueError(f"Checksum mismatch for {name}")
    print(f"Checked {len(assets)} assets")
    return tag, assets


def release(tag, assets):
    if os.environ["GITHUB_REPOSITORY"] != REPO or not re.fullmatch(
        "refs/heads/incoming/[a-f0-9]{32}", os.environ["GITHUB_REF"]
    ):
        raise ValueError("Not a delivery branch")
    def gh(*args):
        return subprocess.check_output(["gh", "release", *args, "--repo", REPO], text=True)
    def inspect():
        # Read digests from the release API, independent of the CLI's asset fields.
        release_id = json.loads(gh("view", tag, "--json", "databaseId"))["databaseId"]
        return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/releases/{release_id}"]))

    try:
        existing = inspect()
    except subprocess.CalledProcessError:
        gh("create", tag, "--draft", "--prerelease", "--latest=false", "--target", "main",
           "--title", "VoxGo " + tag, "--notes", PATCH_RELEASE_NOTES)
        existing = {"draft": True, "assets": []}
    uploaded = {a["name"]: a["digest"] for a in existing["assets"]}
    for name, digest in uploaded.items():
        if name not in assets or digest != "sha256:" + assets[name]["sha256"]:
            raise ValueError("Refusing to replace published content")
    missing = sorted(set(assets) - set(uploaded))
    if not existing["draft"]:
        if missing:
            raise ValueError("Incomplete public release")
        return
    if missing:
        gh("upload", tag, *("ready/" + name for name in missing))
    actual = inspect()["assets"]
    if {a["name"]: a["digest"] for a in actual} != {n: "sha256:" + i["sha256"] for n, i in assets.items()}:
        raise ValueError("Uploaded assets did not match")
    gh("edit", tag, "--draft=false", "--prerelease", "--latest=false")


if __name__ == "__main__":
    if sys.argv[1:] == ["--publish"]:
        data = json.loads(Path("incoming/request.json").read_bytes())
        release(data["tag"], data["assets"])
    else:
        assemble(Path("incoming"), Path("ready"))
