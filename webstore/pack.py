"""Build the ZIP to upload to the Chrome Web Store, without touching extension/.

    python3 webstore/pack.py                                  # every upload
    python3 webstore/pack.py --key-pem perturbation-extension.pem   # first upload only, see webstore/README.md

The ZIP holds extension/ byte for byte, with one difference: manifest.json loses its "key". The key pins the
extension ID for Load unpacked, and the store refuses it on a first upload because the store assigns the ID.
"""
import argparse
import base64
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTENSION = ROOT / "extension"
DIST = ROOT / "dist"

# The store's limits for the manifest fields it shows: the name is the listing title, the description its summary.
NAME_LIMIT = 75
DESCRIPTION_LIMIT = 132


class Problem(Exception):
    pass


def extension_id(public_key_der):
    """The ID Chrome derives from a public key: the first 16 bytes of its SHA-256, each hex digit 0-f as a-p."""
    digest = hashlib.sha256(public_key_der).hexdigest()[:32]
    return "".join(chr(ord("a") + int(c, 16)) for c in digest)


def store_manifest(extension):
    manifest = json.loads((extension / "manifest.json").read_text(encoding="utf-8"))
    problems = []
    if manifest.get("manifest_version") != 3:
        problems.append("manifest_version must be 3: the store no longer accepts Manifest V2")
    if len(manifest.get("name", "")) > NAME_LIMIT:
        problems.append(f"name is {len(manifest['name'])} characters; the store allows {NAME_LIMIT}")
    if len(manifest.get("description", "")) > DESCRIPTION_LIMIT:
        problems.append(f"description is {len(manifest['description'])} characters; the store allows {DESCRIPTION_LIMIT}")
    referenced = [manifest.get("background", {}).get("service_worker"), manifest.get("action", {}).get("default_popup")]
    referenced += list(manifest.get("icons", {}).values()) + list(manifest.get("action", {}).get("default_icon", {}).values())
    for path in filter(None, referenced):
        if not (extension / path).is_file():
            problems.append(f"manifest names {path}, which is not in {extension.name}/")
    if "128" not in manifest.get("icons", {}):
        problems.append("the store needs a 128x128 icon under icons")
    if problems:
        raise Problem("\n".join(problems))
    key = manifest.pop("key", None)
    return manifest, key


def pem_public_key(pem):
    """The DER public key of a private key file, read with openssl so no Python package is needed."""
    if not shutil.which("openssl"):
        raise Problem("openssl is needed to check that the .pem matches the manifest key")
    done = subprocess.run(["openssl", "pkey", "-in", str(pem), "-pubout", "-outform", "DER"], capture_output=True)
    if done.returncode != 0:
        raise Problem(f"{pem} is not a private key openssl can read")
    return done.stdout


def files(extension):
    return sorted(p for p in extension.rglob("*") if p.is_file() and not any(part.startswith(".") for part in p.relative_to(extension).parts))


def build(extension=EXTENSION, dist=DIST, key_pem=None):
    manifest, key = store_manifest(extension)
    if key_pem is not None:
        if key is None:
            raise Problem("--key-pem needs the manifest's key, to check the .pem against it")
        if extension_id(pem_public_key(key_pem)) != extension_id(base64.b64decode(key)):
            raise Problem(f"{key_pem} is not the private half of the manifest key: the store would assign another ID")
    suffix = "-first-upload" if key_pem is not None else ""
    out = dist / f"perturbation-{manifest['version']}-webstore{suffix}.zip"
    dist.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files(extension):
            name = path.relative_to(extension).as_posix()
            if name == "manifest.json":
                z.writestr(name, json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
            else:
                z.write(path, name)
        if key_pem is not None:
            z.write(key_pem, "key.pem")
    return out, (extension_id(base64.b64decode(key)) if key else None)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the Chrome Web Store ZIP from extension/.")
    parser.add_argument("--key-pem", type=Path, help="first upload only: add this private key as key.pem, to ask the store to keep the extension ID")
    args = parser.parse_args(argv)
    try:
        out, unpacked_id = build(key_pem=args.key_pem)
    except Problem as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    print(f"Built {out.relative_to(ROOT)}")
    if unpacked_id:
        print(f"The native host allows extension {unpacked_id}. Check the store's Item ID against it before you submit.")
    if args.key_pem is not None:
        print("This ZIP holds the private key: upload it once, as a draft, and never keep it or reuse it for updates.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
