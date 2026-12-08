"""Download the full live document root over FTP (read-only) for backup / host migration.

Usage: python scripts/ftp-backup.py deploy/ftp-config.json backups/live-YYYYMMDD
"""
import ftplib
import json
import os
import ssl
import sys
import time


def connect(cfg: dict) -> ftplib.FTP:
    if cfg.get("secure"):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        ftp = ftplib.FTP_TLS(context=ctx, timeout=60)
        ftp.connect(cfg["host"], int(cfg.get("port", 21)))
        ftp.login(cfg["username"], cfg["password"])
        ftp.prot_p()
    else:
        ftp = ftplib.FTP(timeout=60)
        ftp.connect(cfg["host"], int(cfg.get("port", 21)))
        ftp.login(cfg["username"], cfg["password"])
    ftp.set_pasv(True)
    return ftp


def walk(ftp: ftplib.FTP, remote: str):
    """Yield (path, is_dir, size) using MLSD."""
    for name, facts in ftp.mlsd(remote or "/"):
        if name in (".", ".."):
            continue
        path = (remote.rstrip("/") + "/" + name) if remote else "/" + name
        kind = facts.get("type")
        if kind == "dir":
            yield path, True, 0
            yield from walk(ftp, path)
        elif kind == "file":
            yield path, False, int(facts.get("size", 0))


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.abspath(sys.argv[2])
    root = (cfg.get("remotePath") or "/").rstrip("/")
    ftp = connect(cfg)
    entries = list(walk(ftp, root))
    files = [(p, s) for p, d, s in entries if not d]
    print(f"Found {len(files)} files, {sum(s for _, s in files) / 1e6:.1f} MB")
    done = skipped = 0
    for remote, size in files:
        rel = remote[len(root):].lstrip("/")
        local = os.path.join(out, *rel.split("/"))
        if os.path.exists(local) and os.path.getsize(local) == size:
            skipped += 1
            continue
        os.makedirs(os.path.dirname(local), exist_ok=True)
        for attempt in range(3):
            try:
                with open(local, "wb") as fh:
                    ftp.retrbinary("RETR " + remote, fh.write)
                break
            except Exception as e:
                print(f"  retry {remote}: {e}")
                time.sleep(2)
                try:
                    ftp.close()
                except Exception:
                    pass
                ftp = connect(cfg)
        done += 1
        if done % 100 == 0:
            print(f"downloaded {done}...")
    ftp.quit()
    print(f"Done. Downloaded {done}, already present {skipped}. Saved to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
