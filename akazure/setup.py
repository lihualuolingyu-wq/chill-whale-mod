"""Apply the integrated character patch to the supported Steam build."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import msvcrt
import re

HERE = Path(__file__).resolve().parent
VERSION = json.loads((HERE / "version.json").read_text())
ASSEMBLIES = ("WhaleFingerProbe", "AkazureHair")
LISTS = ("ScriptingAssemblies.json", "RuntimeInitializeOnLoads.json")

def sha(path):
    if not path.is_file():
        return None
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

def merge(data, name, active):
    if name == LISTS[0]:
        if len(data["names"]) != len(data["types"]):
            raise ValueError("游戏组件清单长度不一致")
        for assembly, enable in active.items():
            dll = assembly + ".dll"
            if enable and dll not in data["names"]:
                data["names"].append(dll)
                data["types"].append(16)
            elif not enable and dll in data["names"]:
                i = data["names"].index(dll)
                data["names"].pop(i)
                data["types"].pop(i)
    else:
        for assembly, enable in active.items():
            items = data["root"]
            matches = [row for row in items if row["assemblyName"] == assembly]
            if enable and not matches:
                items.append(dict(assemblyName=assembly, nameSpace="", className=assembly,
                                  methodName="Init", loadTypes=1, isUnityClass=False))
            elif not enable:
                data["root"] = [row for row in items if row["assemblyName"] != assembly]
    return data

def replace(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src is None:
        dst.unlink(missing_ok=True)
        return
    with tempfile.NamedTemporaryFile(dir=dst.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    finally:
        tmp.unlink(missing_ok=True)

def commit(game, changes, temp):
    undo = []
    try:
        for key, src in changes.items():
            dst = game / key
            old = None
            if dst.is_file():
                old = temp / "undo" / key
                old.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(dst, old)
            replace(src, dst)
            undo.append((dst, old))
    except BaseException:
        for dst, old in reversed(undo):
            replace(old, dst)
        raise

def run(game, uninstall):
    manifest = game.parents[2] / "appmanifest_3548580.acf"
    current = manifest.is_file() and re.search(r'"buildid"\s+"27492737"', manifest.read_text(encoding="utf-8-sig"))
    if not uninstall and not current:
        raise ValueError("仅适用于 Steam Build 27492737。请检查所选的游戏目录。")
    if not uninstall and (game / ".whale-v1.2/state.json").exists():
        raise ValueError("请先用旧版 v1.2.1 的卸载器清理安装记录，验证 Steam 游戏文件后再安装。")
    store = game / ".whale-v1.3"
    store.mkdir(exist_ok=True)
    # Windows releases this lock even if the installer terminates unexpectedly.
    with (store / "lock").open("a+b") as lock, tempfile.TemporaryDirectory(prefix="whale-v13-") as scratch:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        tmp = Path(scratch)
        statefile = store / "state.json"
        state = read(statefile) if statefile.exists() else {}
        changes = {}
        voice = HERE.parent / "WhaleVoice"
        expected_voice = read(HERE / "voice-hashes.json")
        allowed = set(VERSION["original"]) | set(LISTS) | {"Managed/" + a + ".dll" for a in ASSEMBLIES}
        allowed.update("WhaleVoice/" + n for n in expected_voice)
        if not set(state).issubset(allowed):
            raise ValueError("本机备份记录包含未知文件")
        if uninstall:
            if not state:
                print("此目录没有 v1.3 安装记录。")
                return
            for key, entry in state.items():
                dst = game / key
                orig = store / "original" / key
                if entry["before"] and sha(orig) != entry["before"]:
                    raise ValueError("备份校验失败：" + key)
                if key in VERSION["original"] and not current:
                    print("游戏版本已改变，保留当前游戏资源：" + key)
                elif key in LISTS and (not current or sha(dst) != entry["after"]):
                    before = read(orig)
                    was = {a: (a+".dll" in before["names"] if key == LISTS[0] else
                               any(x["assemblyName"] == a for x in before["root"])) for a in ASSEMBLIES}
                    write(tmp / key, merge(read(dst), key, was))
                    changes[key] = tmp / key
                elif sha(dst) == entry["after"]:
                    changes[key] = orig if entry["before"] else None
                else:
                    print("保留已改变的文件：" + key)
            changes[".whale-v1.3/state.json"] = None
            commit(game, changes, tmp)
            for key in state:
                (store / "original" / key).unlink(missing_ok=True)
            print("已卸载。若 Steam 已更新，请在 Steam 中验证游戏文件完整性。")
            return
        payload = HERE.parent / "integrated"
        for name, digest in VERSION["original"].items():
            src = game / name
            if sha(src) != digest:
                if sha(src) != VERSION["installed"][name] and not (name in state and state[name]["before"] == digest and sha(src) == state[name]["after"]):
                    raise ValueError("游戏资源版本不符，请先在 Steam 验证文件完整性：" + name)
                src = store / "original" / name
            if sha(src) != digest:
                raise ValueError("缺少此 Build 的原版资源。请先在 Steam 验证文件完整性：" + name)
            target = tmp / name
            subprocess.run([str(payload / "hpatchz.exe"), str(src),
                            str(payload / "patches" / (name + ".hdiff")), str(target)], check=True)
            changes[name] = target
        changes["Managed/AkazureHair.dll"] = payload / "AkazureHair.dll"
        for name, digest in VERSION["installed"].items():
            if sha(changes[name]) != digest:
                raise ValueError("整合包文件校验失败：" + name)
        if sha(HERE / "WhaleFingerProbe.dll") != VERSION["probe_hash"]:
            raise ValueError("基础组件校验失败")
        changes["Managed/WhaleFingerProbe.dll"] = HERE / "WhaleFingerProbe.dll"
        for name in LISTS:
            write(tmp / name, merge(read(game / name), name, dict.fromkeys(ASSEMBLIES, True)))
            changes[name] = tmp / name
        if voice.is_dir():
            for name, digest in expected_voice.items():
                if sha(voice / name) != digest:
                    raise ValueError("配音包不完整：" + name)
                changes["WhaleVoice/" + name] = voice / name
        for key, src in list(changes.items()):
            before, after = sha(game / key), sha(src)
            if key not in state:
                if before:
                    replace(game / key, store / "original" / key)
                state[key] = dict(before=before, after=after)
            elif before not in (state[key]["after"],state[key]["before"]) and key not in LISTS:
                raise ValueError("已有文件被其他程序修改：" + key)
            state[key]["after"] = after
            if before == after:
                del changes[key]
        write(tmp / "state.json", state)
        changes[".whale-v1.3/state.json"] = tmp / "state.json"
        commit(game, changes, tmp)
        print("蓝色大肥鱼 v1.3.0-rc13 安装完成。")
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("game", type=Path)
    ap.add_argument("--uninstall", action="store_true")
    args = ap.parse_args()
    run(args.game.resolve(), args.uninstall)



