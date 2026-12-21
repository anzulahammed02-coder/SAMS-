"""
utils/auth_enhanced.py - user authentication, roles and account management.

Security-audit changes (all behaviour visible to the pages is preserved unless
noted):
  C1/C2  Password-reset tokens are never returned to the UI.  They are stored
         HASHED, are single-use, expire after 60 minutes (UTC) and are delivered
         out-of-band through utils.mailer.  A redeem step (``reset_password``)
         now exists.
  C4     ``users.role`` ('user' | 'admin') lives in the database.  Admin
         permission checks and the admin write operations are verified here.
  M8     Login/reset throttling, e-mail normalisation, constant-time compare,
         PBKDF2-SHA256 with 600k iterations (legacy 100k hashes still verify
         and are upgraded transparently on the next successful login).
  H7     No more ``DROP TABLE users``.  Existing data is never deleted; a
         verified backup is taken before any schema change.
  H8     All timestamps compared in SQL/Python are UTC.
"""
import hashlib
import hmac
import json
import logging
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from utils.config import db_path as _cfg_db_path
from utils.db_backup import backup_database

log = logging.getLogger("sams.auth")

ALGO = "pbkdf2_sha256"
ITERATIONS = 600_000          # current OWASP guidance for PBKDF2-HMAC-SHA256
LEGACY_ITERATIONS = 100_000   # hashes created by the original code
ROLES = ("user", "admin")
UTC_FMT = "%Y-%m-%d %H:%M:%S"
MAX_PASSWORD_LEN = 128


def _utcnow():
    return datetime.now(timezone.utc)


def _ts(dt):
    return dt.strftime(UTC_FMT)


def _norm_email(email):
    return (email or "").strip().lower()


def _hash_token(token):
    return hashlib.sha256((token or "").strip().encode()).hexdigest()


class UserAuthManager:
    """Enhanced user authentication and management system"""

    MAX_LOGIN_FAILURES, LOGIN_WINDOW_MIN = 5, 15
    MAX_RESET_REQUESTS, RESET_WINDOW_MIN = 3, 60
    MAX_REDEEM_FAILURES, REDEEM_WINDOW_MIN = 5, 15
    RESET_TOKEN_MINUTES = 60
    GENERIC_RESET_MSG = ("If that email address is registered, reset instructions have been sent. "
                         "Please check your inbox.")
    _DUMMY_HASH = None

    def __init__(self, db_path=None):
        self.db_path = str(db_path) if db_path else _cfg_db_path("main")
        self.init_database()

    # ------------------------------------------------------------------ db --
    @contextmanager
    def _conn(self, row=False):
        conn = sqlite3.connect(self.db_path, timeout=10)
        if row:
            conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_database(self):
        """Create / migrate tables.  Never drops or deletes user data."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        db_exists = Path(self.db_path).exists() and Path(self.db_path).stat().st_size > 0

        pending = []
        if db_exists:
            with self._conn() as c:
                tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if "users" in tables:
                    ucols = {r[1] for r in c.execute("PRAGMA table_info(users)")}
                    if "user_id" not in ucols:
                        pending.append("foreign_users")
                    elif "role" not in ucols:
                        pending.append("add_role")
                if "password_reset_tokens" in tables:
                    tcols = {r[1] for r in c.execute("PRAGMA table_info(password_reset_tokens)")}
                    if "created_at" not in tcols:
                        pending.append("legacy_tokens")
        if pending:
            # Verified backup first.  A BackupError propagates and aborts the migration.
            backup_database(self.db_path)

        with self._conn() as c:
            if "foreign_users" in pending:
                # Another module once created an incompatible `users` table.  Keep its
                # data by renaming it (never DROP), then create the canonical table.
                legacy = "users_legacy_" + _utcnow().strftime("%Y%m%d%H%M%S")
                c.execute(f'ALTER TABLE users RENAME TO "{legacy}"')
                log.warning("Incompatible users table preserved as %s", legacy)

            c.execute('''CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                profile_picture TEXT,
                language_preference TEXT DEFAULT 'en',
                two_fa_enabled BOOLEAN DEFAULT 0,
                two_fa_secret TEXT,
                deleted_at TIMESTAMP,
                role TEXT NOT NULL DEFAULT 'user' CHECK(role IN ('user','admin'))
            )''')
            if "add_role" in pending:
                c.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user' "
                          "CHECK(role IN ('user','admin'))")

            c.execute('''CREATE TABLE IF NOT EXISTS user_activity (
                activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                module_name TEXT NOT NULL,
                action TEXT NOT NULL,
                action_details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )''')
            c.execute('''CREATE TABLE IF NOT EXISTS user_feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                feedback_type TEXT NOT NULL,
                module_name TEXT NOT NULL,
                subject TEXT NOT NULL,
                description TEXT NOT NULL,
                rating INTEGER,
                screenshot_path TEXT,
                anonymous BOOLEAN DEFAULT 0,
                allow_contact BOOLEAN DEFAULT 0,
                status TEXT DEFAULT 'submitted',
                admin_notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )''')
            # NOTE: `token` now holds the SHA-256 hash of the emailed token.
            c.execute('''CREATE TABLE IF NOT EXISTS password_reset_tokens (
                token_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token TEXT UNIQUE NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                used_at TIMESTAMP,
                created_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )''')
            if "legacy_tokens" in pending:
                c.execute("ALTER TABLE password_reset_tokens ADD COLUMN created_at TIMESTAMP")
                # Old tokens were stored in clear text: retire them (rows are kept).
                c.execute("UPDATE password_reset_tokens SET used_at=? WHERE used_at IS NULL",
                          (_ts(_utcnow()),))
            c.execute('''CREATE TABLE IF NOT EXISTS notifications (
                notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                notification_type TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )''')
            c.execute('''CREATE TABLE IF NOT EXISTS social_logins (
                social_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                provider TEXT NOT NULL,
                provider_id TEXT NOT NULL,
                provider_email TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                UNIQUE(provider, provider_id)
            )''')
            c.execute('''CREATE TABLE IF NOT EXISTS auth_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identifier TEXT NOT NULL,
                kind TEXT NOT NULL,
                attempted_at TEXT NOT NULL
            )''')
            for stmt in (
                'CREATE INDEX IF NOT EXISTS idx_users_email_lower ON users(lower(email))',
                'CREATE INDEX IF NOT EXISTS idx_activity_user ON user_activity(user_id)',
                'CREATE INDEX IF NOT EXISTS idx_feedback_user ON user_feedback(user_id)',
                'CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id)',
                'CREATE INDEX IF NOT EXISTS idx_auth_attempts ON auth_attempts(identifier, kind, attempted_at)',
            ):
                c.execute(stmt)

    # ------------------------------------------------------------ passwords --
    def hash_password(self, password):
        """Salted PBKDF2-HMAC-SHA256.  Format: pbkdf2_sha256$iterations$salt$hash"""
        salt = secrets.token_hex(16)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), ITERATIONS)
        return f"{ALGO}${ITERATIONS}${salt}${dk.hex()}"

    def verify_password(self, password, hash_value):
        """Constant-time verification; understands the new and the legacy format."""
        try:
            parts = (hash_value or "").split("$")
            if len(parts) == 4 and parts[0] == ALGO:
                iters, salt, expected = int(parts[1]), parts[2], parts[3]
            elif len(parts) == 2:            # legacy: salt$hash (100k iterations)
                iters, (salt, expected) = LEGACY_ITERATIONS, parts
            else:
                return False
            dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iters)
            return hmac.compare_digest(dk.hex(), expected)
        except Exception:
            return False

    def needs_rehash(self, hash_value):
        parts = (hash_value or "").split("$")
        if len(parts) != 4 or parts[0] != ALGO:
            return True
        try:
            return int(parts[1]) < ITERATIONS
        except ValueError:
            return True

    def validate_password_strength(self, password):
        errors = []
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        if len(password) > MAX_PASSWORD_LEN:
            errors.append(f"Password must be at most {MAX_PASSWORD_LEN} characters long")
        if not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")
        if not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")
        if not re.search(r'[0-9]', password):
            errors.append("Password must contain at least one digit")
        if not re.search(r'[!@#$%^&*]', password):
            errors.append("Password must contain at least one special character (!@#$%^&*)")
        return errors

    def validate_email(self, email):
        email = (email or "").strip()
        if len(email) > 254:
            return False
        return re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email) is not None

    def validate_name(self, name):
        """Returns an error message or None."""
        name = (name or "").strip()
        if not name:
            return "Name is required"
        if len(name) > 80:
            return "Name must be at most 80 characters"
        if re.search(r'[<>\x00-\x1f]', name):
            return "Name contains invalid characters"
        return None

    # ------------------------------------------------------------ throttling --
    def _record_attempt(self, identifier, kind):
        now = _utcnow()
        with self._conn() as c:
            c.execute("INSERT INTO auth_attempts (identifier, kind, attempted_at) VALUES (?,?,?)",
                      (identifier, kind, _ts(now)))
            c.execute("DELETE FROM auth_attempts WHERE attempted_at < ?", (_ts(now - timedelta(days=1)),))

    def _is_throttled(self, identifier, kind, limit, window_min):
        cutoff = _ts(_utcnow() - timedelta(minutes=window_min))
        with self._conn() as c:
            n = c.execute("SELECT COUNT(*) FROM auth_attempts WHERE identifier=? AND kind=? AND attempted_at>=?",
                          (identifier, kind, cutoff)).fetchone()[0]
        return n >= limit

    def _clear_attempts(self, identifier, kinds):
        with self._conn() as c:
            for k in kinds:
                c.execute("DELETE FROM auth_attempts WHERE identifier=? AND kind=?", (identifier, k))

    # ---------------------------------------------------- register / login --
    def register_user(self, email, password, confirm_password, name):
        """Register new user"""
        try:
            email = _norm_email(email)
            if not self.validate_email(email):
                return False, "Invalid email format"
            name_err = self.validate_name(name)
            if name_err:
                return False, name_err
            name = name.strip()
            if password != confirm_password:
                return False, "Passwords do not match"
            pwd_errors = self.validate_password_strength(password)
            if pwd_errors:
                return False, "\n".join(pwd_errors)

            pwd_hash = self.hash_password(password)
            with self._conn() as c:
                if c.execute("SELECT 1 FROM users WHERE lower(email)=?", (email,)).fetchone():
                    return False, "Email already registered"
                cur = c.execute("INSERT INTO users (email, password_hash, name, is_active, role) "
                                "VALUES (?,?,?,1,'user')", (email, pwd_hash, name))
                c.execute("INSERT INTO user_activity (user_id, module_name, action, action_details) "
                          "VALUES (?,?,?,?)", (cur.lastrowid, "Authentication", "User registered", None))
            return True, "Registration successful!"
        except sqlite3.IntegrityError:
            return False, "Email already registered"
        except Exception as e:
            log.error("Registration error: %s", type(e).__name__)
            return False, "Registration error. Please try again."

    def login_user(self, email, password):
        """Login user -> (success, user_id, message)"""
        generic = "Invalid email or password"
        try:
            email = _norm_email(email)
            if self._is_throttled(email, "login_fail", self.MAX_LOGIN_FAILURES, self.LOGIN_WINDOW_MIN):
                return False, None, "Too many failed login attempts. Please try again in a few minutes."
            with self._conn(row=True) as c:
                row = c.execute("SELECT user_id, password_hash, is_active, deleted_at FROM users "
                                "WHERE lower(email)=?", (email,)).fetchone()
            if row is None:
                if UserAuthManager._DUMMY_HASH is None:
                    UserAuthManager._DUMMY_HASH = self.hash_password(secrets.token_hex(8))
                self.verify_password(password or "", UserAuthManager._DUMMY_HASH)  # equalise timing
                self._record_attempt(email, "login_fail")
                return False, None, generic
            if not self.verify_password(password or "", row["password_hash"]):
                self._record_attempt(email, "login_fail")
                return False, None, generic
            if not row["is_active"] or row["deleted_at"]:
                return False, None, "Account is inactive"

            user_id = row["user_id"]
            with self._conn() as c:
                if self.needs_rehash(row["password_hash"]):
                    c.execute("UPDATE users SET password_hash=? WHERE user_id=?",
                              (self.hash_password(password), user_id))
                c.execute("UPDATE users SET last_login=? WHERE user_id=?", (_ts(_utcnow()), user_id))
                c.execute("INSERT INTO user_activity (user_id, module_name, action, action_details) "
                          "VALUES (?,?,?,?)", (user_id, "Authentication", "User logged in", None))
            self._clear_attempts(email, ["login_fail"])
            return True, user_id, "Login successful!"
        except Exception as e:
            log.error("Login error: %s", type(e).__name__)
            return False, None, "Login error. Please try again."

    # ------------------------------------------------------ password reset --
    def request_password_reset(self, email, deliver=None):
        """Start a password reset.

        ALWAYS returns the same generic message (no account enumeration).  The
        token is handed ONLY to ``deliver(email, token)`` (default: utils.mailer)
        and is never returned to the caller.
        """
        email = _norm_email(email)
        if not self.validate_email(email):
            return False, "Please enter a valid email address"
        try:
            if self._is_throttled(email, "reset_request", self.MAX_RESET_REQUESTS, self.RESET_WINDOW_MIN):
                return True, self.GENERIC_RESET_MSG
            self._record_attempt(email, "reset_request")
            with self._conn() as c:
                row = c.execute("SELECT user_id FROM users WHERE lower(email)=? AND is_active=1 "
                                "AND deleted_at IS NULL", (email,)).fetchone()
                if row:
                    token = secrets.token_urlsafe(32)
                    now = _utcnow()
                    c.execute("UPDATE password_reset_tokens SET used_at=? WHERE user_id=? AND used_at IS NULL",
                              (_ts(now), row[0]))
                    c.execute("INSERT INTO password_reset_tokens (user_id, token, expires_at, created_at) "
                              "VALUES (?,?,?,?)",
                              (row[0], _hash_token(token),
                               _ts(now + timedelta(minutes=self.RESET_TOKEN_MINUTES)), _ts(now)))
                else:
                    token = None
            if token:
                if deliver is None:
                    from utils.mailer import deliver_reset_token as deliver
                try:
                    deliver(email, token)
                except Exception as exc:       # never leak the token through an error message
                    log.error("Reset delivery failed: %s", type(exc).__name__)
        except Exception as e:
            log.error("Password reset request error: %s", type(e).__name__)
        return True, self.GENERIC_RESET_MSG

    def reset_password(self, email, token, new_password, confirm_password):
        """Redeem a reset token (single use, 60-minute lifetime)."""
        bad = "Invalid or expired reset code"
        try:
            email = _norm_email(email)
            if self._is_throttled(email, "redeem_fail", self.MAX_REDEEM_FAILURES, self.REDEEM_WINDOW_MIN):
                return False, "Too many attempts. Please try again later."
            if new_password != confirm_password:
                return False, "Passwords do not match"
            pwd_errors = self.validate_password_strength(new_password)
            if pwd_errors:
                return False, "\n".join(pwd_errors)

            with self._conn(row=True) as c:
                row = c.execute(
                    '''SELECT t.token_id, t.user_id, t.expires_at FROM password_reset_tokens t
                       JOIN users u ON u.user_id = t.user_id
                       WHERE t.token=? AND t.used_at IS NULL AND lower(u.email)=?
                         AND u.is_active=1 AND u.deleted_at IS NULL''',
                    (_hash_token(token), email)).fetchone()
            expired = True
            if row:
                try:
                    exp = datetime.strptime(row["expires_at"][:19], UTC_FMT).replace(tzinfo=timezone.utc)
                    expired = exp <= _utcnow()
                except (ValueError, TypeError):
                    expired = True
            if not row or expired:
                self._record_attempt(email, "redeem_fail")
                return False, bad

            now = _ts(_utcnow())
            with self._conn() as c:
                c.execute("UPDATE users SET password_hash=? WHERE user_id=?",
                          (self.hash_password(new_password), row["user_id"]))
                c.execute("UPDATE password_reset_tokens SET used_at=? WHERE user_id=? AND used_at IS NULL",
                          (now, row["user_id"]))
                c.execute("INSERT INTO user_activity (user_id, module_name, action, action_details) "
                          "VALUES (?,?,?,?)", (row["user_id"], "Authentication", "Password reset", None))
            self._clear_attempts(email, ["redeem_fail", "login_fail"])
            return True, "Password reset successful! You can now log in."
        except Exception as e:
            log.error("Password reset error: %s", type(e).__name__)
            return False, "Password reset failed. Please try again."

    # ---------------------------------------------------------- user info --
    def get_user_info(self, user_id):
        try:
            with self._conn(row=True) as c:
                r = c.execute('''SELECT user_id, email, name, created_at, last_login,
                                        profile_picture, language_preference, two_fa_enabled, role
                                 FROM users WHERE user_id=? AND deleted_at IS NULL''', (user_id,)).fetchone()
            return dict(r) if r else None
        except Exception as e:
            log.error("get_user_info error: %s", type(e).__name__)
            return None

    def is_user_active(self, user_id):
        """True only if the account exists, is active and not deleted."""
        try:
            with self._conn() as c:
                r = c.execute("SELECT 1 FROM users WHERE user_id=? AND is_active=1 AND deleted_at IS NULL",
                              (user_id,)).fetchone()
            return r is not None
        except Exception:
            return False

    def get_user_role(self, user_id):
        try:
            with self._conn() as c:
                r = c.execute("SELECT role FROM users WHERE user_id=? AND is_active=1 AND deleted_at IS NULL",
                              (user_id,)).fetchone()
            return r[0] if r else None
        except Exception:
            return None

    def is_admin(self, user_id):
        return self.get_user_role(user_id) == "admin"

    def count_active_admins(self):
        with self._conn() as c:
            return c.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND is_active=1 "
                             "AND deleted_at IS NULL").fetchone()[0]

    def set_user_role_by_email(self, email, role):
        """Trusted/local use only (CLI script, tests).  Not exposed in the web UI."""
        if role not in ROLES:
            return False, f"Role must be one of {ROLES}"
        email = _norm_email(email)
        with self._conn() as c:
            r = c.execute("SELECT user_id, role FROM users WHERE lower(email)=? AND deleted_at IS NULL",
                          (email,)).fetchone()
            if not r:
                return False, "No such user"
            if r[1] == "admin" and role != "admin":
                n = c.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND is_active=1 "
                              "AND deleted_at IS NULL").fetchone()[0]
                if n <= 1:
                    return False, "Cannot demote the last administrator"
            c.execute("UPDATE users SET role=? WHERE user_id=?", (role, r[0]))
        return True, f"Role set to {role}"

    def update_user_profile(self, user_id, name=None, language_preference=None):
        try:
            updates, params = [], []
            if name:
                err = self.validate_name(name)
                if err:
                    return False, err
                updates.append("name = ?")
                params.append(name.strip())
            if language_preference:
                updates.append("language_preference = ?")
                params.append(language_preference)
            if not updates:
                return False, "No updates provided"
            params.append(user_id)
            with self._conn() as c:
                c.execute(f"UPDATE users SET {', '.join(updates)} WHERE user_id = ?", params)
            return True, "Profile updated successfully"
        except Exception as e:
            log.error("update_user_profile error: %s", type(e).__name__)
            return False, "Could not update profile"

    def change_password(self, user_id, old_password, new_password, confirm_password):
        try:
            if new_password != confirm_password:
                return False, "New passwords do not match"
            pwd_errors = self.validate_password_strength(new_password)
            if pwd_errors:
                return False, "\n".join(pwd_errors)
            with self._conn() as c:
                r = c.execute("SELECT password_hash FROM users WHERE user_id=?", (user_id,)).fetchone()
                if not r or not self.verify_password(old_password, r[0]):
                    return False, "Current password is incorrect"
                c.execute("UPDATE users SET password_hash=? WHERE user_id=?",
                          (self.hash_password(new_password), user_id))
                c.execute("UPDATE password_reset_tokens SET used_at=? WHERE user_id=? AND used_at IS NULL",
                          (_ts(_utcnow()), user_id))
            return True, "Password changed successfully"
        except Exception as e:
            log.error("change_password error: %s", type(e).__name__)
            return False, "Could not change password"

    # ----------------------------------------------------------- activity --
    def log_activity(self, user_id, module_name, action, details=None):
        try:
            details_json = json.dumps(details, default=str) if details else None
            with self._conn() as c:
                c.execute("INSERT INTO user_activity (user_id, module_name, action, action_details) "
                          "VALUES (?,?,?,?)", (user_id, module_name, action, details_json))
        except Exception as e:
            log.error("log_activity error: %s", type(e).__name__)

    def get_activity_history(self, user_id, days=7, module_filter=None, limit=100):
        try:
            cutoff = _ts(_utcnow() - timedelta(days=days))       # UTC, same clock as CURRENT_TIMESTAMP
            query = ("SELECT activity_id, module_name, action, action_details, timestamp "
                     "FROM user_activity WHERE user_id = ? AND timestamp >= ?")
            params = [user_id, cutoff]
            if module_filter:
                query += " AND module_name = ?"
                params.append(module_filter)
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            with self._conn(row=True) as c:
                return [dict(r) for r in c.execute(query, params).fetchall()]
        except Exception as e:
            log.error("get_activity_history error: %s", type(e).__name__)
            return []

    def clear_activity_history(self, user_id, days=None, module_filter=None):
        try:
            with self._conn() as c:
                if days is None:
                    c.execute("DELETE FROM user_activity WHERE user_id = ?", (user_id,))
                else:
                    cutoff = _ts(_utcnow() - timedelta(days=days))
                    if module_filter:
                        c.execute("DELETE FROM user_activity WHERE user_id = ? AND module_name = ? "
                                  "AND timestamp < ?", (user_id, module_filter, cutoff))
                    else:
                        c.execute("DELETE FROM user_activity WHERE user_id = ? AND timestamp < ?",
                                  (user_id, cutoff))
            return True, "History cleared successfully"
        except Exception as e:
            log.error("clear_activity_history error: %s", type(e).__name__)
            return False, "Could not clear history"

    # ----------------------------------------------------------- feedback --
    def submit_feedback(self, user_id, feedback_type, module_name, subject, description,
                        rating=None, screenshot_path=None, anonymous=False, allow_contact=False):
        try:
            with self._conn() as c:
                cur = c.execute('''INSERT INTO user_feedback
                    (user_id, feedback_type, module_name, subject, description,
                     rating, screenshot_path, anonymous, allow_contact)
                    VALUES (?,?,?,?,?,?,?,?,?)''',
                    (user_id, feedback_type, module_name, subject, description,
                     rating, screenshot_path, anonymous, allow_contact))
                fid = cur.lastrowid
            return True, fid, "Feedback submitted successfully!"
        except Exception as e:
            log.error("submit_feedback error: %s", type(e).__name__)
            return False, None, "Could not submit feedback"

    def get_user_feedback_history(self, user_id):
        try:
            with self._conn(row=True) as c:
                rows = c.execute('''SELECT feedback_id, feedback_type, module_name, subject,
                                           description, rating, status, created_at, updated_at
                                    FROM user_feedback WHERE user_id = ?
                                    ORDER BY created_at DESC''', (user_id,)).fetchall()
            return [dict(r) for r in rows]
        except Exception as e:
            log.error("get_user_feedback_history error: %s", type(e).__name__)
            return []

    # ------------------------------------------------------ account delete --
    def delete_account(self, user_id):
        """Soft delete user account (refuses to remove the last administrator)."""
        try:
            with self._conn() as c:
                r = c.execute("SELECT role FROM users WHERE user_id=? AND deleted_at IS NULL",
                              (user_id,)).fetchone()
                if r and r[0] == "admin":
                    n = c.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND is_active=1 "
                                  "AND deleted_at IS NULL").fetchone()[0]
                    if n <= 1:
                        return False, "The last administrator account cannot be deleted"
                c.execute("UPDATE users SET deleted_at=?, is_active=0 WHERE user_id=?",
                          (_ts(_utcnow()), user_id))
            return True, "Account deleted successfully"
        except Exception as e:
            log.error("delete_account error: %s", type(e).__name__)
            return False, "Could not delete account"

    # ------------------------------------------------- admin operations ----
    def _require_admin(self, actor_id):
        if not self.is_admin(actor_id):
            raise PermissionError("Administrator permission required")

    def admin_list_users(self, actor_id):
        self._require_admin(actor_id)
        with self._conn(row=True) as c:
            rows = c.execute('''SELECT user_id, email, name, created_at, last_login, is_active,
                                       language_preference, role
                                FROM users WHERE deleted_at IS NULL
                                ORDER BY created_at DESC''').fetchall()
        return [dict(r) for r in rows]

    def admin_set_user_active(self, actor_id, target_id, active):
        self._require_admin(actor_id)
        if not active and int(target_id) == int(actor_id):
            return False, "You cannot deactivate your own account"
        with self._conn() as c:
            t = c.execute("SELECT role, is_active FROM users WHERE user_id=? AND deleted_at IS NULL",
                          (target_id,)).fetchone()
            if not t:
                return False, "No such user"
            if not active and t[0] == "admin" and t[1]:
                n = c.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND is_active=1 "
                              "AND deleted_at IS NULL").fetchone()[0]
                if n <= 1:
                    return False, "Cannot deactivate the last administrator"
            c.execute("UPDATE users SET is_active=? WHERE user_id=?", (1 if active else 0, target_id))
        return True, "User updated"

    def admin_delete_user(self, actor_id, target_id):
        self._require_admin(actor_id)
        if int(target_id) == int(actor_id):
            return False, "You cannot delete your own account here"
        return self.delete_account(target_id)

    def admin_update_feedback_status(self, actor_id, feedback_id, status, admin_notes=None):
        self._require_admin(actor_id)
        with self._conn() as c:
            c.execute("UPDATE user_feedback SET status=?, admin_notes=COALESCE(?, admin_notes), "
                      "updated_at=? WHERE feedback_id=?", (status, admin_notes, _ts(_utcnow()), feedback_id))
        return True, "Feedback updated"
