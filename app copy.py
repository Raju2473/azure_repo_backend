import os
import re
import csv
import io
import secrets
import hashlib
import warnings
import socket
from datetime import datetime, timedelta, timezone

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_mail import Mail, Message
from flask_jwt_extended import JWTManager, create_access_token
from flask_cors import CORS

import numpy as np
import joblib
from tensorflow.keras.models import load_model
from sqlalchemy import text, func

import pymysql
pymysql.install_as_MySQLdb()

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def as_naive_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


app = Flask(__name__)
CORS(app)

LOG_FILE = "powerpulse_debug.log"


def dbg(*parts):
    msg = " ".join(str(p) for p in parts)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass
    print(msg, flush=True)


MYSQL_DB_URL = os.getenv(
    "DB_URL",
    "mysql+pymysql://root:@localhost:3306/powerpulse_backend"
)

DB_FALLBACK_SQLITE = (os.getenv("DB_FALLBACK_SQLITE", "1").strip() == "1")
SQLITE_FALLBACK_URL = os.getenv("SQLITE_FALLBACK_URL", "sqlite:///powerpulse_fallback.db")

app.config["SQLALCHEMY_DATABASE_URI"] = MYSQL_DB_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 280,
    "pool_timeout": 30,
    "connect_args": {
        "connect_timeout": 20,
        "read_timeout": 20,
        "write_timeout": 20,
        "charset": "utf8mb4"
    }
}

app.config["JWT_SECRET_KEY"] = os.getenv(
    "JWT_SECRET_KEY",
    "powerpulse_super_secret_key_2026_secure_12345"
)


def getenv_str(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


app.config["MAIL_SERVER"] = getenv_str("MAIL_SERVER", "smtp.gmail.com")
app.config["MAIL_PORT"] = int(getenv_str("MAIL_PORT", "587") or "587")
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False
app.config["MAIL_USERNAME"] = getenv_str("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = getenv_str("MAIL_PASSWORD")

default_sender_env = getenv_str("MAIL_DEFAULT_SENDER")
if default_sender_env:
    app.config["MAIL_DEFAULT_SENDER"] = default_sender_env
elif app.config["MAIL_USERNAME"]:
    app.config["MAIL_DEFAULT_SENDER"] = f"PowerPulse <{app.config['MAIL_USERNAME']}>"
else:
    app.config["MAIL_DEFAULT_SENDER"] = ""

app.config["MAIL_TIMEOUT"] = 20
socket.setdefaulttimeout(20)

DEV_OTP_FALLBACK = (os.getenv("DEV_OTP_FALLBACK", "1").strip() == "1")

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
mail = Mail(app)
jwt = JWTManager(app)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SEQ_LEN = 30

MODEL_PATH = os.getenv("MODEL_PATH", "energy_lstm_model.keras")
SCALER_PATH = os.getenv("SCALER_PATH", "scaler.save")
SARIMA_MODEL_PATH = os.getenv("SARIMA_MODEL_PATH", "energy_sarima_model.pkl")

model = None
scaler = None
sarima_model_fit = None


def load_energy_artifacts():
    global model, scaler

    if model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
        model = load_model(MODEL_PATH, compile=False)

    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")

        if scaler is None:
            if not os.path.exists(SCALER_PATH):
                raise FileNotFoundError(f"Scaler file not found: {SCALER_PATH}")
            scaler = joblib.load(SCALER_PATH)

        for warn in w:
            msg = str(warn.message)
            if "InconsistentVersionWarning" in msg or "Trying to unpickle estimator" in msg:
                dbg("⚠️ scikit-learn version mismatch for scaler.save")
                dbg("Fix: install same scikit-learn version used during training or recreate scaler.save")
                break


def load_sarima_artifact():
    global sarima_model_fit
    if sarima_model_fit is None:
        if not os.path.exists(SARIMA_MODEL_PATH):
            raise FileNotFoundError(f"SARIMA model file not found: {SARIMA_MODEL_PATH}")
        sarima_model_fit = joblib.load(SARIMA_MODEL_PATH)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    consumer_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    mandal = db.Column(db.String(120), nullable=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    org_name = db.Column(db.String(180), nullable=False, index=True)
    board_id = db.Column(db.String(80), nullable=False, index=True)
    email = db.Column(db.String(180), nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    __table_args__ = (
        db.UniqueConstraint("org_name", "email", name="uniq_admin_org_email"),
        db.UniqueConstraint("org_name", "board_id", name="uniq_admin_org_boardid"),
    )


class PasswordResetOTP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(10), nullable=False)
    email = db.Column(db.String(180), nullable=False, index=True)
    org_name = db.Column(db.String(180), nullable=True, index=True)
    otp_hash = db.Column(db.String(255), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    verified_at = db.Column(db.DateTime, nullable=True)
    reset_token_hash = db.Column(db.String(255), nullable=True)
    reset_expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)


class Consumer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    consumer_no = db.Column(db.String(50), unique=True, nullable=False, index=True)
    consumer_name = db.Column(db.String(120), nullable=False)
    mandal = db.Column(db.String(120), nullable=False, index=True)
    sector_type = db.Column(db.String(50), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow)


class BoardUsageRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    consumer_id = db.Column(db.Integer, db.ForeignKey("consumer.id"), nullable=False, index=True)
    consumer = db.relationship("Consumer", backref=db.backref("usage_records", lazy=True))
    reading_month = db.Column(db.Integer, nullable=False, index=True)
    reading_year = db.Column(db.Integer, nullable=False, index=True)
    previous_reading = db.Column(db.Float, nullable=False)
    current_reading = db.Column(db.Float, nullable=False)
    units_used = db.Column(db.Float, nullable=False)
    source_file = db.Column(db.String(255), nullable=True)
    imported_at = db.Column(db.DateTime, default=utcnow)

    __table_args__ = (
        db.UniqueConstraint(
            "consumer_id", "reading_month", "reading_year",
            name="uniq_consumer_month_year_usage"
        ),
    )


class LiveMandalUsage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mandal = db.Column(db.String(120), nullable=False, index=True)
    reading_time = db.Column(db.DateTime, nullable=False, index=True)
    current_month_usage = db.Column(db.Float, nullable=False, default=0.0)
    today_usage = db.Column(db.Float, nullable=False, default=0.0)
    current_load = db.Column(db.Float, nullable=False, default=0.0)
    source = db.Column(db.String(50), nullable=False, default="board_sync")


class DailyUsageInput(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    consumer_no = db.Column(db.String(50), nullable=False, index=True)
    usage_date = db.Column(db.Date, nullable=False, index=True)
    usage_kwh = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    __table_args__ = (
        db.UniqueConstraint("consumer_no", "usage_date", name="uniq_consumer_daily_usage"),
    )


def ok(data=None, status=200):
    payload = {"ok": True}
    if data is not None:
        payload.update(data)
    return jsonify(payload), status


def fail(message, status=400):
    return jsonify({"ok": False, "error": message}), status


def valid_email(email: str) -> bool:
    return bool(email and EMAIL_REGEX.match(email))


def hash_password(pw: str) -> str:
    return bcrypt.generate_password_hash(pw).decode("utf-8")


def check_password(pw: str, pw_hash: str) -> bool:
    return bcrypt.check_password_hash(pw_hash, pw)


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def generate_otp() -> str:
    return f"{secrets.randbelow(10**6):06d}"


def email_is_configured() -> bool:
    return bool(
        app.config.get("MAIL_USERNAME")
        and app.config.get("MAIL_PASSWORD")
        and app.config.get("MAIL_DEFAULT_SENDER")
    )


def find_account(role: str, email: str, org_name: str | None):
    if role == "user":
        return User.query.filter_by(email=email).first()
    if role == "admin":
        if not org_name:
            return None
        return Admin.query.filter_by(email=email, org_name=org_name).first()
    return None


def generate_board_id(org_name: str) -> str:
    for _ in range(50):
        part1 = f"{secrets.randbelow(1000):03d}"
        part2 = f"{secrets.randbelow(10000):04d}"
        board_id = f"UB-{part1}-{part2}"
        exists = Admin.query.filter_by(org_name=org_name, board_id=board_id).first()
        if not exists:
            return board_id
    raise RuntimeError("Could not generate unique board ID. Try again.")


def generate_consumer_id() -> str:
    last_user = User.query.filter(User.consumer_id.like("CN%")) \
        .order_by(User.id.desc()) \
        .first()

    if not last_user or not last_user.consumer_id:
        return "CN1001"

    try:
        last_num = int(last_user.consumer_id[2:])
        print(last_num)
    except ValueError:
        return "CN1001"

    if last_num < 1000:
        last_num = 1000

    return f"CN{last_num + 1}"


def parse_int(value, field_name):
    try:
        return int(str(value).strip())
    except Exception:
        raise ValueError(f"Invalid integer for {field_name}")


def parse_float(value, field_name):
    try:
        return float(str(value).strip())
    except Exception:
        raise ValueError(f"Invalid number for {field_name}")


def normalize_text(value: str) -> str:
    return (value or "").strip()


def upsert_consumer(consumer_no: str, consumer_name: str, mandal: str, sector_type: str):
    consumer = Consumer.query.filter_by(consumer_no=consumer_no).first()

    if consumer:
        consumer.consumer_name = consumer_name
        consumer.mandal = mandal
        consumer.sector_type = sector_type
        return consumer

    consumer = Consumer(
        consumer_no=consumer_no,
        consumer_name=consumer_name,
        mandal=mandal,
        sector_type=sector_type
    )
    db.session.add(consumer)
    db.session.flush()
    return consumer


def parse_usage_date(date_str: str):
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except Exception:
        raise ValueError("usageDate must be in YYYY-MM-DD format")


def get_last_30_db_values(consumer_no: str):
    rows = DailyUsageInput.query.filter_by(consumer_no=consumer_no).order_by(
        DailyUsageInput.usage_date.asc()
    ).all()

    if len(rows) < SEQ_LEN:
        raise ValueError(f"At least {SEQ_LEN} daily usage records are required for prediction")

    values = [float(r.usage_kwh) for r in rows[-SEQ_LEN:]]
    return values, rows[-SEQ_LEN:]


def send_email_otp_sync(to_email: str, otp: str, role: str):
    subject = "Password Reset Verification Code"
    body = (
        f"Your {role.upper()} password reset verification code is: {otp}\n\n"
        f"This code will expire in 10 minutes.\n"
        f"If you didn't request this, ignore this email."
    )

    msg = Message(
        subject=subject,
        recipients=[to_email],
        body=body,
        sender=app.config["MAIL_DEFAULT_SENDER"],
    )
    mail.send(msg)


def send_email_otp(to_email: str, otp: str, role: str):
    result = {"ok": False, "error": None, "fallback": False}

    try:
        dbg("EMAIL DEBUG START")
        dbg("TO =", to_email)
        dbg("ROLE =", role)
        dbg("MAIL_SERVER =", app.config.get("MAIL_SERVER"))
        dbg("MAIL_PORT =", app.config.get("MAIL_PORT"))
        dbg("MAIL_USERNAME =", app.config.get("MAIL_USERNAME"))
        dbg("MAIL_DEFAULT_SENDER =", app.config.get("MAIL_DEFAULT_SENDER"))
        dbg("EMAIL_CONFIGURED =", email_is_configured())

        if not email_is_configured():
            raise ValueError("Email not configured")

        send_email_otp_sync(to_email, otp, role)
        result["ok"] = True
        dbg("EMAIL SENT SUCCESSFULLY")
        dbg("EMAIL DEBUG END")
        return result

    except Exception as e:
        result["ok"] = False
        result["error"] = repr(e)
        dbg("EMAIL SEND FAILED")
        dbg("EMAIL ERROR =", repr(e))
        dbg("EMAIL DEBUG END")

        if DEV_OTP_FALLBACK:
            dbg("EMAIL FAILED, USING DEV FALLBACK")
            dbg("OTP =", otp)
            result["ok"] = True
            result["fallback"] = True
            return result

        return result


def try_db_connection() -> tuple[bool, str]:
    try:
        db.session.execute(text("SELECT 1"))
        db.session.commit()
        return True, "connected"
    except Exception as e:
        db.session.rollback()
        return False, str(e)


def init_db_or_fallback():
    ok_db, msg = try_db_connection()
    if ok_db:
        dbg("✅ DB connected:", app.config["SQLALCHEMY_DATABASE_URI"])
        return

    dbg("❌ DB connection failed!")
    dbg("DB URI:", app.config["SQLALCHEMY_DATABASE_URI"])
    dbg("Error:", msg)

    dbg("✅ Fix steps (XAMPP):")
    dbg("1) Open XAMPP Control Panel")
    dbg("2) Start MySQL")
    dbg("3) Ensure port is 3306")
    dbg("4) Then run: python app.py")

    if DB_FALLBACK_SQLITE:
        dbg("⚠️ Falling back to SQLite (dev mode).")
        app.config["SQLALCHEMY_DATABASE_URI"] = SQLITE_FALLBACK_URL

        try:
            db.session.remove()
        except Exception:
            pass

        try:
            db.engine.dispose()
        except Exception:
            pass

        try:
            db.session.execute(text("SELECT 1"))
            db.session.commit()
            dbg("✅ SQLite fallback connected.")
        except Exception as e:
            db.session.rollback()
            dbg("❌ SQLite fallback also failed:", e)


@app.get("/")
def home():
    return ok({"message": "PowerPulse backend running"})


@app.get("/health")
def health():
    return ok({"status": "ok"})


@app.get("/db-check")
def db_check():
    try:
        db.session.execute(text("SELECT 1"))
        return ok({"db": "connected", "uri": app.config["SQLALCHEMY_DATABASE_URI"]})
    except Exception as e:
        return fail(f"db error: {str(e)}", 500)


@app.get("/mail-check")
def mail_check():
    dbg("MAIL CHECK ROUTE HIT")
    return ok({
        "mail_configured": email_is_configured(),
        "MAIL_SERVER": app.config.get("MAIL_SERVER"),
        "MAIL_PORT": app.config.get("MAIL_PORT"),
        "MAIL_USERNAME": app.config.get("MAIL_USERNAME"),
        "MAIL_DEFAULT_SENDER": app.config.get("MAIL_DEFAULT_SENDER"),
        "DEV_OTP_FALLBACK": DEV_OTP_FALLBACK
    })


@app.get("/test-mail")
def test_mail():
    try:
        dbg("TEST MAIL ROUTE HIT")
        dbg("MAIL_USERNAME =", app.config.get("MAIL_USERNAME"))
        dbg("MAIL_DEFAULT_SENDER =", app.config.get("MAIL_DEFAULT_SENDER"))
        dbg("EMAIL_CONFIGURED =", email_is_configured())

        if not email_is_configured():
            raise ValueError("Email not configured")

        msg = Message(
            subject="PowerPulse Test Mail",
            recipients=[app.config.get("MAIL_USERNAME")],
            body="This is a PowerPulse test mail.",
            sender=app.config["MAIL_DEFAULT_SENDER"],
        )
        mail.send(msg)

        dbg("TEST MAIL SENT OK")
        return jsonify({"ok": True, "message": "Test mail sent"})
    except Exception as e:
        dbg("TEST MAIL FAILED =", repr(e))
        return jsonify({"ok": False, "error": str(e)}), 500


@app.get("/debug/user-consumer")
def debug_user_consumer():
    try:
        consumer_no = (request.args.get("consumerNo") or "").strip()
        if not consumer_no:
            return fail("consumerNo required")

        user = User.query.filter_by(consumer_id=consumer_no).first()
        if not user:
            return fail("User not found", 404)

        return ok({
            "userId": user.id,
            "consumerId": user.consumer_id,
            "fullName": user.full_name,
            "email": user.email,
            "mandal": user.mandal,
            "createdAt": user.created_at.isoformat() if user.created_at else None
        })
    except Exception as e:
        return fail(str(e), 500)


@app.get("/debug/daily-usage-table")
def debug_daily_usage_table():
    try:
        db.session.execute(text("SELECT 1 FROM daily_usage_input LIMIT 1"))
        return ok({"message": "daily_usage_input table exists"})
    except Exception as e:
        return fail(str(e), 500)


@app.post("/auth/user/register")
def user_register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("fullName") or "").strip()
    email = (data.get("email") or "").strip().lower()
    mandal = (data.get("mandal") or "").strip()
    password = data.get("password") or ""
    confirm = data.get("confirmPassword") or ""

    if not full_name:
        return fail("Full name required")
    if not valid_email(email):
        return fail("Invalid email")
    if len(password) < 6:
        return fail("Password must be at least 6 characters")
    if password != confirm:
        return fail("Passwords do not match")
    if User.query.filter_by(email=email).first():
        return fail("User already exists", 409)

    consumer_id = generate_consumer_id()

    u = User(
        consumer_id=consumer_id,
        full_name=full_name,
        email=email,
        mandal=mandal if mandal else None,
        password_hash=hash_password(password)
    )
    db.session.add(u)
    db.session.commit()

    return ok({
        "message": "User registered",
        "consumerId": consumer_id,
        "mandal": u.mandal
    })


@app.post("/auth/user/login")
def user_login():
    try:
        data = request.get_json(silent=True) or {}
        print("LOGIN raw json =", data, flush=True)

        email = str(
            data.get("email")
            or data.get("userEmail")
            or ""
        ).strip().lower()

        password = str(
            data.get("password")
            or data.get("userPassword")
            or ""
        ).strip()

        print("LOGIN email =", email, flush=True)
        print("LOGIN password empty =", password == "", flush=True)

        if not email or not password:
            return jsonify({
                "ok": False,
                "error": "Email and password are required"
            }), 400

        user = User.query.filter(func.lower(User.email) == email).first()
        print("LOGIN user found =", user is not None, flush=True)

        if not user:
            return jsonify({
                "ok": False,
                "error": "User not found"
            }), 404

        if not bcrypt.check_password_hash(user.password_hash, password):
            return jsonify({
                "ok": False,
                "error": "Invalid password"
            }), 401

        access_token = create_access_token(identity=user.email)

        return jsonify({
            "ok": True,
            "message": "Login successful",
            "accessToken": access_token,
            "email": user.email,
            "fullName": user.full_name,
            "consumerNo": user.consumer_id
        }), 200

    except Exception as e:
        print("LOGIN exception =", str(e), flush=True)
        return jsonify({
            "ok": False,
            "error": str(e)
        }), 500
@app.get("/auth/user-profile")
def get_user_profile():
    try:
        email = (request.args.get("email") or "").strip().lower()

        if not email:
            return fail("email required", 400)

        if not valid_email(email):
            return fail("Invalid email", 400)

        u = User.query.filter_by(email=email).first()

        if not u:
            return fail("User not found", 404)

        return ok({
            "user": {
                "id": u.id,
                "fullName": u.full_name,
                "email": u.email,
                "consumerNo": u.consumer_id,
                "mandal": u.mandal
            }
        })

    except Exception as e:
        return fail(str(e), 500)


@app.post("/auth/admin/register")
def admin_register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("fullName") or "").strip()
    org_name = (data.get("orgName") or "").strip()
    email = (data.get("email") or "").strip().lower()
    board_id = (data.get("boardId") or "").strip()
    password = data.get("password") or ""
    confirm = data.get("confirmPassword") or ""

    if not full_name:
        return fail("Full name required")
    if not org_name:
        return fail("Organization name required")
    if not valid_email(email):
        return fail("Invalid email")
    if len(password) < 6:
        return fail("Password must be at least 6 characters")
    if password != confirm:
        return fail("Passwords do not match")

    if Admin.query.filter_by(org_name=org_name, email=email).first():
        return fail("Admin already exists for this organization and email", 409)

    if not board_id:
        board_id = generate_board_id(org_name)

    if Admin.query.filter_by(org_name=org_name, board_id=board_id).first():
        return fail("Board ID already exists for this organization", 409)

    a = Admin(
        full_name=full_name,
        org_name=org_name,
        board_id=board_id,
        email=email,
        password_hash=hash_password(password),
    )
    db.session.add(a)
    db.session.commit()

    return ok({"message": "Admin created", "boardId": board_id})


@app.post("/auth/admin/login")
def admin_login():
    data = request.get_json(silent=True) or {}
    org_name = (data.get("orgName") or "").strip()
    board_id = (data.get("boardId") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not org_name:
        return fail("Organization name required")
    if not board_id:
        return fail("boardId required")
    if not valid_email(email) or not password:
        return fail("Email and password required")

    a = Admin.query.filter_by(org_name=org_name, board_id=board_id, email=email).first()
    if not a or not check_password(password, a.password_hash):
        return fail("Invalid credentials", 401)

    token = create_access_token(
        identity={"role": "admin", "adminId": a.id, "orgName": a.org_name}
    )
    return ok({"accessToken": token, "role": "admin"})


@app.post("/auth/forgot/request")
def forgot_request():
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    org_name = (data.get("orgName") or "").strip() if role == "admin" else None

    dbg("FORGOT REQUEST START")
    dbg("role =", role)
    dbg("email =", email)
    dbg("org_name =", org_name)

    if role not in ("user", "admin"):
        return fail("role must be 'user' or 'admin'")
    if not valid_email(email):
        return fail("Invalid email")
    if role == "admin" and not org_name:
        return fail("orgName required for admin")

    acct = find_account(role, email, org_name)
    dbg("account found =", bool(acct))

    if not acct:
        dbg("No matching account, OTP not created")
        dbg("FORGOT REQUEST END")
        return ok({"message": "If the account exists, an OTP has been sent."})

    otp = generate_otp()
    otp_hash = sha256(otp)

    PasswordResetOTP.query.filter_by(role=role, email=email, org_name=org_name).delete()

    rec = PasswordResetOTP(
        role=role,
        email=email,
        org_name=org_name,
        otp_hash=otp_hash,
        expires_at=utcnow() + timedelta(minutes=10),
    )
    db.session.add(rec)
    db.session.commit()

    dbg("OTP stored in DB")
    dbg("Generated OTP =", otp)

    send_result = send_email_otp(email, otp, role)
    dbg("send_result =", send_result)

    if not send_result.get("ok"):
        dbg("Email failed, deleting OTP row")
        db.session.delete(rec)
        db.session.commit()
        dbg("FORGOT REQUEST END")
        return fail(f"Email send failed: {send_result.get('error')}", 500)

    if send_result.get("fallback"):
        dbg("DEV fallback used")
        dbg("FORGOT REQUEST END")
        return ok({"message": "OTP generated (DEV mode). Check powerpulse_debug.log for OTP."})

    dbg("OTP email sent")
    dbg("FORGOT REQUEST END")
    return ok({"message": "OTP sent to email"})


@app.post("/auth/forgot/verify")
def forgot_verify():
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    org_name = (data.get("orgName") or "").strip() if role == "admin" else None
    otp = (data.get("otp") or "").strip()

    if role not in ("user", "admin"):
        return fail("role must be 'user' or 'admin'")
    if not valid_email(email):
        return fail("Invalid email")
    if role == "admin" and not org_name:
        return fail("orgName required for admin")
    if not otp or len(otp) != 6 or not otp.isdigit():
        return fail("Invalid OTP format")

    rec = PasswordResetOTP.query.filter_by(role=role, email=email, org_name=org_name).first()
    if not rec:
        return fail("OTP not requested or expired", 400)

    now = utcnow()
    exp = as_naive_utc(rec.expires_at)
    if exp is None or now > exp:
        db.session.delete(rec)
        db.session.commit()
        return fail("OTP expired", 400)

    if sha256(otp) != rec.otp_hash:
        return fail("Incorrect OTP", 401)

    reset_token = secrets.token_urlsafe(32)
    rec.verified_at = utcnow()
    rec.reset_token_hash = sha256(reset_token)
    rec.reset_expires_at = utcnow() + timedelta(minutes=15)
    db.session.commit()

    return ok({"message": "OTP verified", "resetToken": reset_token})


@app.post("/auth/forgot/reset")
def forgot_reset():
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    org_name = (data.get("orgName") or "").strip() if role == "admin" else None

    reset_token = (data.get("resetToken") or "").strip()
    new_pw = data.get("newPassword") or ""
    confirm = data.get("confirmPassword") or ""

    if role not in ("user", "admin"):
        return fail("role must be 'user' or 'admin'")
    if not valid_email(email):
        return fail("Invalid email")
    if role == "admin" and not org_name:
        return fail("orgName required for admin")
    if not reset_token:
        return fail("resetToken required")
    if len(new_pw) < 6:
        return fail("Password must be at least 6 characters")
    if new_pw != confirm:
        return fail("Passwords do not match")

    rec = PasswordResetOTP.query.filter_by(role=role, email=email, org_name=org_name).first()
    if not rec or not rec.reset_token_hash:
        return fail("Reset not authorized. Verify OTP first.", 400)

    now = utcnow()
    reset_exp = as_naive_utc(rec.reset_expires_at)
    if reset_exp is None or now > reset_exp:
        db.session.delete(rec)
        db.session.commit()
        return fail("Reset token expired. Request OTP again.", 400)

    if sha256(reset_token) != rec.reset_token_hash:
        return fail("Invalid resetToken", 401)

    acct = find_account(role, email, org_name)
    if not acct:
        return fail("Account not found", 404)

    acct.password_hash = hash_password(new_pw)
    db.session.delete(rec)
    db.session.commit()

    return ok({"message": "Password updated successfully"})


@app.post("/admin/import-board-csv")
def import_board_csv():
    try:
        if "file" not in request.files:
            return fail("CSV file is required as form-data key 'file'")

        file = request.files["file"]
        if not file or not file.filename:
            return fail("No file selected")

        if not file.filename.lower().endswith(".csv"):
            return fail("Only CSV files are supported for now")

        content = file.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(content))

        required_columns = {
            "consumer_no",
            "consumer_name",
            "mandal",
            "sector_type",
            "reading_month",
            "reading_year",
            "previous_reading",
            "current_reading"
        }

        if not reader.fieldnames:
            return fail("CSV has no header row")

        csv_columns = {c.strip() for c in reader.fieldnames}
        missing = required_columns - csv_columns
        if missing:
            return fail(f"Missing CSV columns: {', '.join(sorted(missing))}")

        imported_count = 0
        updated_count = 0
        row_no = 1

        for row in reader:
            row_no += 1

            consumer_no = normalize_text(row.get("consumer_no"))
            consumer_name = normalize_text(row.get("consumer_name"))
            mandal = normalize_text(row.get("mandal"))
            sector_type = normalize_text(row.get("sector_type"))

            reading_month = parse_int(row.get("reading_month"), "reading_month")
            reading_year = parse_int(row.get("reading_year"), "reading_year")
            previous_reading = parse_float(row.get("previous_reading"), "previous_reading")
            current_reading = parse_float(row.get("current_reading"), "current_reading")

            if not consumer_no:
                raise ValueError(f"Row {row_no}: consumer_no required")
            if not consumer_name:
                raise ValueError(f"Row {row_no}: consumer_name required")
            if not mandal:
                raise ValueError(f"Row {row_no}: mandal required")
            if not sector_type:
                raise ValueError(f"Row {row_no}: sector_type required")
            if reading_month < 1 or reading_month > 12:
                raise ValueError(f"Row {row_no}: reading_month must be between 1 and 12")
            if reading_year < 2000 or reading_year > 2100:
                raise ValueError(f"Row {row_no}: invalid reading_year")
            if current_reading < previous_reading:
                raise ValueError(f"Row {row_no}: current_reading cannot be less than previous_reading")

            units_used = current_reading - previous_reading

            consumer = upsert_consumer(
                consumer_no=consumer_no,
                consumer_name=consumer_name,
                mandal=mandal,
                sector_type=sector_type
            )

            existing = BoardUsageRecord.query.filter_by(
                consumer_id=consumer.id,
                reading_month=reading_month,
                reading_year=reading_year
            ).first()

            if existing:
                existing.previous_reading = previous_reading
                existing.current_reading = current_reading
                existing.units_used = units_used
                existing.source_file = file.filename
                updated_count += 1
            else:
                rec = BoardUsageRecord(
                    consumer_id=consumer.id,
                    reading_month=reading_month,
                    reading_year=reading_year,
                    previous_reading=previous_reading,
                    current_reading=current_reading,
                    units_used=units_used,
                    source_file=file.filename
                )
                db.session.add(rec)
                imported_count += 1

        db.session.commit()

        return ok({
            "message": "Board CSV imported successfully",
            "importedRows": imported_count,
            "updatedRows": updated_count,
            "fileName": file.filename
        })

    except Exception as e:
        db.session.rollback()
        return fail(str(e), 400)


@app.get("/admin/dashboard-summary")
def admin_dashboard_summary():
    try:
        month = request.args.get("month", type=int)
        year = request.args.get("year", type=int)
        mandal = (request.args.get("mandal") or "").strip()

        if not month or not year:
            return fail("month and year are required")

        q = db.session.query(
            func.coalesce(func.sum(BoardUsageRecord.units_used), 0.0).label("total_demand"),
            func.count(func.distinct(BoardUsageRecord.consumer_id)).label("total_consumers"),
            func.coalesce(func.avg(BoardUsageRecord.units_used), 0.0).label("avg_units_per_user")
        ).join(Consumer, Consumer.id == BoardUsageRecord.consumer_id).filter(
            BoardUsageRecord.reading_month == month,
            BoardUsageRecord.reading_year == year
        )

        if mandal:
            q = q.filter(Consumer.mandal == mandal)

        result = q.first()

        total_demand = float(result.total_demand or 0.0)
        total_consumers = int(result.total_consumers or 0)
        avg_units_per_user = float(result.avg_units_per_user or 0.0)

        predicted_demand = round(total_demand * 1.033, 2)

        return ok({
            "month": month,
            "year": year,
            "mandal": mandal if mandal else None,
            "totalDemand": total_demand,
            "totalConsumers": total_consumers,
            "avgUnitsPerUser": avg_units_per_user,
            "predictedDemand": predicted_demand
        })

    except Exception as e:
        return fail(str(e), 500)


@app.get("/admin/monthly-demand-trend")
def monthly_demand_trend():
    try:
        mandal = (request.args.get("mandal") or "").strip()

        q = db.session.query(
            BoardUsageRecord.reading_year,
            BoardUsageRecord.reading_month,
            func.coalesce(func.sum(BoardUsageRecord.units_used), 0.0).label("total_demand")
        ).join(Consumer, Consumer.id == BoardUsageRecord.consumer_id)

        if mandal:
            q = q.filter(Consumer.mandal == mandal)

        rows = q.group_by(
            BoardUsageRecord.reading_year,
            BoardUsageRecord.reading_month
        ).order_by(
            BoardUsageRecord.reading_year.asc(),
            BoardUsageRecord.reading_month.asc()
        ).all()

        trend = []
        for r in rows:
            trend.append({
                "year": int(r.reading_year),
                "month": int(r.reading_month),
                "totalDemand": float(r.total_demand or 0.0)
            })

        return ok({"trend": trend})

    except Exception as e:
        return fail(str(e), 500)


@app.post("/board/live-usage/update")
def board_live_usage_update():
    try:
        data = request.get_json(silent=True) or {}

        mandal = (data.get("mandal") or "").strip()
        current_month_usage = float(data.get("currentMonthUsage") or 0.0)
        today_usage = float(data.get("todayUsage") or 0.0)
        current_load = float(data.get("currentLoad") or 0.0)

        if not mandal:
            return fail("mandal required")

        rec = LiveMandalUsage(
            mandal=mandal,
            reading_time=utcnow(),
            current_month_usage=current_month_usage,
            today_usage=today_usage,
            current_load=current_load,
            source="board_api"
        )
        db.session.add(rec)
        db.session.commit()

        return ok({"message": "Live usage updated"})

    except Exception as e:
        db.session.rollback()
        return fail(str(e), 400)


@app.get("/admin/live-dashboard")
def admin_live_dashboard():
    try:
        mandal = (request.args.get("mandal") or "").strip()
        if not mandal:
            return fail("mandal required")

        rec = LiveMandalUsage.query.filter_by(mandal=mandal).order_by(
            LiveMandalUsage.reading_time.desc()
        ).first()

        if rec:
            return ok({
                "mandal": rec.mandal,
                "totalDemand": rec.current_month_usage,
                "todayUsage": rec.today_usage,
                "currentLoad": rec.current_load,
                "timestamp": rec.reading_time.isoformat(),
                "source": "live_table"
            })

        now = datetime.now()
        month = now.month
        year = now.year

        q = db.session.query(
            func.coalesce(func.sum(BoardUsageRecord.units_used), 0.0).label("total_demand"),
            func.coalesce(func.avg(BoardUsageRecord.units_used), 0.0).label("avg_units")
        ).join(
            Consumer, Consumer.id == BoardUsageRecord.consumer_id
        ).filter(
            Consumer.mandal == mandal,
            BoardUsageRecord.reading_month == month,
            BoardUsageRecord.reading_year == year
        )

        result = q.first()

        total_demand = float(result.total_demand or 0.0)
        avg_units = float(result.avg_units or 0.0)

        today_usage = round(avg_units / 30, 2) if avg_units > 0 else 0.0
        current_load = round(today_usage / 24, 2) if today_usage > 0 else 0.0

        return ok({
            "mandal": mandal,
            "totalDemand": total_demand,
            "todayUsage": today_usage,
            "currentLoad": current_load,
            "timestamp": utcnow().isoformat(),
            "source": "derived_from_board_usage"
        })

    except Exception as e:
        return fail(str(e), 500)


@app.post("/user/daily-usage")
def save_daily_usage():
    try:
        data = request.get_json(silent=True)
        dbg("SAVE DAILY USAGE payload =", data)

        if data is None:
            return fail("Request body must be JSON", 400)

        if not isinstance(data, dict):
            return fail(
                "Request body must be JSON object like "
                "{'consumerNo':'CN1002','usageDate':'2026-03-07','usageKwh':12.5}",
                400
            )

        consumer_no = str(data.get("consumerNo") or "").strip().upper()
        usage_date_str = str(data.get("usageDate") or "").strip()
        usage_kwh = data.get("usageKwh")

        dbg("consumer_no =", consumer_no)
        dbg("usage_date_str =", usage_date_str)
        dbg("usage_kwh =", usage_kwh)

        if not consumer_no:
            return fail("consumerNo required", 400)

        # accept both old and new formats
        if not re.fullmatch(r"CN\d{4,6}", consumer_no):
            return fail("consumerNo must be like CN1002 or CN000014", 400)

        if not usage_date_str:
            return fail("usageDate required", 400)

        if usage_kwh is None:
            return fail("usageKwh required", 400)

        usage_date = parse_usage_date(usage_date_str)

        try:
            usage_kwh = float(usage_kwh)
        except (TypeError, ValueError):
            return fail("usageKwh must be a valid number", 400)

        if usage_kwh < 0:
            return fail("usageKwh cannot be negative", 400)

        user = User.query.filter_by(consumer_id=consumer_no).first()
        dbg("user found =", bool(user))

        if not user:
            return fail(f"Invalid consumerNo. User not found: {consumer_no}", 404)

        existing = DailyUsageInput.query.filter_by(
            consumer_no=consumer_no,
            usage_date=usage_date
        ).first()

        if existing:
            existing.usage_kwh = usage_kwh
            message = "Daily usage updated"
        else:
            row = DailyUsageInput(
                consumer_no=consumer_no,
                usage_date=usage_date,
                usage_kwh=usage_kwh
            )
            db.session.add(row)
            message = "Daily usage stored"

        db.session.commit()

        dbg("SAVE DAILY USAGE SUCCESS =", consumer_no, usage_date.isoformat(), usage_kwh)

        return ok({
            "message": message,
            "consumerNo": consumer_no,
            "fullName": user.full_name,
            "mandal": getattr(user, "mandal", None),
            "usageDate": usage_date.isoformat(),
            "usageKwh": usage_kwh
        })

    except ValueError as e:
        db.session.rollback()
        dbg("VALUE ERROR in /user/daily-usage =", repr(e))
        return fail(str(e), 400)

    except Exception as e:
        db.session.rollback()
        dbg("ERROR in /user/daily-usage =", repr(e))
        return fail(str(e), 400)
    
@app.get("/user/daily-usage-history")
def daily_usage_history():
    try:
        consumer_no = (request.args.get("consumerNo") or "").strip()
        dbg("HISTORY consumerNo =", consumer_no)

        if not consumer_no:
            return fail("consumerNo required")

        rows = DailyUsageInput.query.filter_by(consumer_no=consumer_no).order_by(
            DailyUsageInput.usage_date.asc()
        ).all()

        history = [
            {
                "usageDate": r.usage_date.isoformat(),
                "usageKwh": float(r.usage_kwh)
            }
            for r in rows
        ]

        dbg("HISTORY rows found =", len(history))

        return ok({
            "consumerNo": consumer_no,
            "count": len(history),
            "history": history
        })

    except Exception as e:
        dbg("ERROR in /user/daily-usage-history =", repr(e))
        return fail(str(e), 500)


def build_model_input_from_values(values):
    arr = np.array(values, dtype=np.float32)

    if arr.shape != (SEQ_LEN,):
        raise ValueError(f"'values' must contain exactly {SEQ_LEN} numbers")

    if np.isnan(arr).any() or np.isinf(arr).any():
        raise ValueError("Input contains NaN or Inf")

    scaled = scaler.transform(arr.reshape(-1, 1))
    X = scaled.reshape(1, SEQ_LEN, 1)
    return X


@app.post("/predict")
def predict():
    try:
        load_energy_artifacts()
        payload = request.get_json(silent=True) or {}

        values = payload.get("values")
        if not isinstance(values, list):
            return jsonify(ok=False, error="Provide 'values' as a list of 30 numbers"), 400

        X = build_model_input_from_values(values)
        pred_scaled = model.predict(X, verbose=0)
        pred_actual = scaler.inverse_transform(pred_scaled)

        next_day_prediction = float(pred_actual[0][0])

        return jsonify(
            ok=True,
            prediction={
                "next_day_energy": next_day_prediction
            }
        )
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 400


@app.post("/predict-next-30")
def predict_next_30():
    try:
        load_energy_artifacts()
        payload = request.get_json(silent=True) or {}

        values = payload.get("values")
        if not isinstance(values, list):
            return jsonify(ok=False, error="Provide 'values' as a list of 30 numbers"), 400

        arr = np.array(values, dtype=np.float32)
        if arr.shape != (SEQ_LEN,):
            return jsonify(ok=False, error="Input must contain exactly 30 numbers"), 400

        if np.isnan(arr).any() or np.isinf(arr).any():
            return jsonify(ok=False, error="Input contains NaN or Inf"), 400

        current_input = scaler.transform(arr.reshape(-1, 1)).flatten()
        future_predictions_scaled = []

        for _ in range(30):
            model_input = current_input.reshape(1, SEQ_LEN, 1)
            pred_scaled = model.predict(model_input, verbose=0)[0][0]
            future_predictions_scaled.append(pred_scaled)
            current_input = np.append(current_input[1:], pred_scaled)

        future_predictions = scaler.inverse_transform(
            np.array(future_predictions_scaled).reshape(-1, 1)
        ).flatten()

        return jsonify(
            ok=True,
            predictions={
                "next_30_days": [float(x) for x in future_predictions]
            }
        )
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 400


@app.get("/predict-from-db")
def predict_from_db():
    try:
        load_energy_artifacts()

        consumer_no = (request.args.get("consumerNo") or "").strip()
        if not consumer_no:
            return fail("consumerNo required")

        values, rows = get_last_30_db_values(consumer_no)

        X = build_model_input_from_values(values)
        pred_scaled = model.predict(X, verbose=0)
        pred_actual = scaler.inverse_transform(pred_scaled)
        next_day_prediction = float(pred_actual[0][0])

        return ok({
            "consumerNo": consumer_no,
            "basedOnDates": [r.usage_date.isoformat() for r in rows],
            "inputValues": values,
            "prediction": {
                "next_day_energy": next_day_prediction
            }
        })

    except Exception as e:
        return fail(str(e), 400)


@app.get("/predict-next-30-from-db")
def predict_next_30_from_db():
    try:
        load_energy_artifacts()

        consumer_no = (request.args.get("consumerNo") or "").strip().upper()
        if not consumer_no:
            return fail("consumerNo required", 400)

        values, rows = get_last_30_db_values(consumer_no)

        arr = np.array(values, dtype=np.float32)
        if arr.shape != (SEQ_LEN,):
            return fail(f"Exactly {SEQ_LEN} DB values are required", 400)

        if np.isnan(arr).any() or np.isinf(arr).any():
            return fail("Stored DB values contain NaN or Inf", 400)

        current_input = scaler.transform(arr.reshape(-1, 1)).flatten()
        future_predictions_scaled = []

        for _ in range(30):
            model_input = current_input.reshape(1, SEQ_LEN, 1)
            pred_scaled = model.predict(model_input, verbose=0)[0][0]
            future_predictions_scaled.append(pred_scaled)
            current_input = np.append(current_input[1:], pred_scaled)

        future_predictions = scaler.inverse_transform(
            np.array(future_predictions_scaled).reshape(-1, 1)
        ).flatten()

        daily_predictions = [round(float(x), 2) for x in future_predictions]
        total_kwh = round(float(np.sum(future_predictions)), 2)

        # For electricity billing: 1 unit = 1 kWh
        total_units = total_kwh

        # Week-wise split
        week_1 = round(sum(daily_predictions[0:7]), 2)
        week_2 = round(sum(daily_predictions[7:14]), 2)
        week_3 = round(sum(daily_predictions[14:21]), 2)
        week_4 = round(sum(daily_predictions[21:28]), 2)
        week_5 = round(sum(daily_predictions[28:30]), 2)

        weekly_usage = [
            {"week": "Week 1", "days": "1-7", "units": week_1, "kwh": week_1},
            {"week": "Week 2", "days": "8-14", "units": week_2, "kwh": week_2},
            {"week": "Week 3", "days": "15-21", "units": week_3, "kwh": week_3},
            {"week": "Week 4", "days": "22-28", "units": week_4, "kwh": week_4},
            {"week": "Week 5", "days": "29-30", "units": week_5, "kwh": week_5},
        ]

        graph_points = [
            {
                "day": i + 1,
                "label": f"Day {i + 1}",
                "usage": daily_predictions[i],
                "units": daily_predictions[i],
                "kwh": daily_predictions[i]
            }
            for i in range(30)
        ]

        based_on_dates = [r.usage_date.isoformat() for r in rows]

        return ok({
            "consumerNo": consumer_no,
            "basedOnDates": based_on_dates,
            "last30Input": [round(float(v), 2) for v in values],
            "predictionSummary": {
                "nextMonthUsageUnits": total_units,
                "nextMonthUsageKwh": total_kwh,
                "averageDailyUnits": round(total_units / 30, 2),
                "averageDailyKwh": round(total_kwh / 30, 2)
            },
            "predictions": {
                "next_30_days": daily_predictions
            },
            "weeklyUsage": weekly_usage,
            "graphData": graph_points
        })

    except Exception as e:
        return fail(str(e), 400)
        

@app.get("/predict-next-month-cost-from-db")
def predict_next_month_cost_from_db():
    try:
        load_energy_artifacts()

        consumer_no = (request.args.get("consumerNo") or "").strip()
        rate_per_unit = float(request.args.get("ratePerUnit", 20))

        if not consumer_no:
            return fail("consumerNo required")
        if rate_per_unit < 0:
            return fail("ratePerUnit cannot be negative")

        values, _ = get_last_30_db_values(consumer_no)

        arr = np.array(values, dtype=np.float32)
        current_input = scaler.transform(arr.reshape(-1, 1)).flatten()
        future_predictions_scaled = []

        for _ in range(30):
            model_input = current_input.reshape(1, SEQ_LEN, 1)
            pred_scaled = model.predict(model_input, verbose=0)[0][0]
            future_predictions_scaled.append(pred_scaled)
            current_input = np.append(current_input[1:], pred_scaled)

        future_predictions = scaler.inverse_transform(
            np.array(future_predictions_scaled).reshape(-1, 1)
        ).flatten()

        next_month_consumption = float(np.sum(future_predictions))
        estimated_cost = float(next_month_consumption * rate_per_unit)

        return ok({
            "consumerNo": consumer_no,
            "nextMonthConsumptionKwh": next_month_consumption,
            "ratePerUnit": rate_per_unit,
            "estimatedCost": estimated_cost
        })

    except Exception as e:
        return fail(str(e), 400)


@app.get("/predict-sarima-next-30")
def predict_sarima_next_30():
    try:
        load_sarima_artifact()

        forecast = sarima_model_fit.forecast(steps=30)
        forecast_list = [float(x) for x in np.array(forecast).flatten()]
        next_month_consumption = float(np.sum(forecast_list))
        estimated_cost = float((next_month_consumption * 20) / 1000)

        return ok({
            "predictions": {
                "next_30_days": forecast_list,
                "next_month_consumption": next_month_consumption,
                "estimated_cost_formula_output": estimated_cost
            }
        })

    except Exception as e:
        return fail(str(e), 400)


if __name__ == "__main__":
    dbg("######## REAL BACKEND STARTED ########")
    dbg("__file__ =", __file__)
    dbg("MAIL_USERNAME =", app.config.get("MAIL_USERNAME"))
    dbg("MAIL_DEFAULT_SENDER =", app.config.get("MAIL_DEFAULT_SENDER"))
    dbg("MAIL_CONFIGURED =", email_is_configured())
    dbg("DEV_OTP_FALLBACK =", DEV_OTP_FALLBACK)
    dbg("MODEL_PATH =", MODEL_PATH)
    dbg("SCALER_PATH =", SCALER_PATH)
    dbg("SARIMA_MODEL_PATH =", SARIMA_MODEL_PATH)

    with app.app_context():
        init_db_or_fallback()

        ok_db, _ = try_db_connection()
        if ok_db:
            try:
                db.create_all()
                dbg("DB create_all completed")
            except Exception as e:
                dbg("WARNING: db.create_all failed:", repr(e))
                try:
                    db.session.rollback()
                except Exception:
                    pass
                try:
                    db.session.remove()
                except Exception:
                    pass
        else:
            dbg("Skipping db.create_all because DB is not connected")

        try:
            load_energy_artifacts()
            dbg("ML artifacts loaded")
        except Exception as e:
            dbg("WARNING: Could not load LSTM artifacts:", repr(e))

        try:
            load_sarima_artifact()
            dbg("SARIMA artifact loaded")
        except Exception as e:
            dbg("WARNING: Could not load SARIMA artifact:", repr(e))

    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)