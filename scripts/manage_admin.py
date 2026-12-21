"""
Administrator management for SAMS (audit fix C4).  There are NO default admin
accounts or passwords.  Run from the project folder:

    python -m scripts.manage_admin create  --email you@example.com --name "Your Name"
    python -m scripts.manage_admin promote --email existing.user@example.com
    python -m scripts.manage_admin demote  --email someone@example.com
    python -m scripts.manage_admin list
    python -m scripts.manage_admin backup

Optional: --db C:\\path\\to\\smart_agriculture.db   (default: the project's main database)

Passwords are typed at a hidden prompt and are never printed or logged.
A verified backup is taken automatically before any schema migration.
"""
import argparse
import getpass
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.auth_enhanced import UserAuthManager  # noqa: E402
from utils.config import db_path  # noqa: E402
from utils.db_backup import backup_database  # noqa: E402


def _manager(args):
    return UserAuthManager(args.db or db_path("main"))


def cmd_create(args, prompt=getpass.getpass):
    mgr = _manager(args)
    pw = prompt("Password for the new administrator: ")
    if pw != prompt("Confirm password: "):
        print("ERROR: passwords do not match.")
        return 1
    ok, msg = mgr.register_user(args.email, pw, pw, args.name)
    if not ok:
        print("ERROR:", msg)
        return 1
    ok, msg = mgr.set_user_role_by_email(args.email, "admin")
    if ok:
        print("OK: administrator created - " + args.email.strip().lower())
        return 0
    print("ERROR: " + msg)
    return 1


def cmd_promote(args, **_):
    ok, msg = _manager(args).set_user_role_by_email(args.email, "admin")
    print(("OK: " if ok else "ERROR: ") + msg)
    return 0 if ok else 1


def cmd_demote(args, **_):
    ok, msg = _manager(args).set_user_role_by_email(args.email, "user")
    print(("OK: " if ok else "ERROR: ") + msg)
    return 0 if ok else 1


def cmd_list(args, **_):
    mgr = _manager(args)
    import sqlite3
    with sqlite3.connect(mgr.db_path) as c:
        rows = c.execute("SELECT email, name, is_active FROM users WHERE role='admin' "
                         "AND deleted_at IS NULL ORDER BY email").fetchall()
    if not rows:
        print("No administrators exist yet. Use:  python -m scripts.manage_admin create --email ... --name ...")
    for email, name, active in rows:
        print(f"{email}  ({name})  {'active' if active else 'INACTIVE'}")
    return 0


def cmd_backup(args, **_):
    path = backup_database(args.db or db_path("main"))
    print(f"Backup written to: {path}" if path else "Nothing to back up (database file does not exist yet).")
    return 0


def main(argv=None, prompt=getpass.getpass):
    ap = argparse.ArgumentParser(description="Manage SAMS administrators")
    ap.add_argument("--db", help="path to the SQLite database (default: project main DB)")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("create", "promote", "demote"):
        sp = sub.add_parser(name)
        sp.add_argument("--email", required=True)
        if name == "create":
            sp.add_argument("--name", required=True)
    sub.add_parser("list")
    sub.add_parser("backup")
    args = ap.parse_args(argv)
    fn = {"create": cmd_create, "promote": cmd_promote, "demote": cmd_demote,
          "list": cmd_list, "backup": cmd_backup}[args.command]
    return fn(args, prompt=prompt) if args.command == "create" else fn(args)


if __name__ == "__main__":
    sys.exit(main())
