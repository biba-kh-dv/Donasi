
import hashlib
import hmac
import json
import secrets
import sqlite3
import uuid

from datetime import date
from pathlib import Path


# ==================================================
# KONFIGURASI DATABASE
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_DB_PATH = (
    PROJECT_ROOT / "data" / "donasichain.db"
)


# ==================================================
# KONEKSI DATABASE
# ==================================================

def get_connection(db_path=None):
    """Membuka koneksi database SQLite."""

    path = Path(db_path) if db_path else DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row

    return connection


# ==================================================
# INISIALISASI DATABASE DAN TABEL
# ==================================================

def initialize_database(db_path=None):
    """Membuat tabel dan trigger perlindungan database."""

    connection = get_connection(db_path)

    try:

        # Tabel blockchain
        connection.execute("""
            CREATE TABLE IF NOT EXISTS blocks (
                block_index INTEGER PRIMARY KEY,
                transaction_id TEXT NOT NULL UNIQUE,
                program_id TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                amount INTEGER NOT NULL CHECK(amount >= 0),
                timestamp TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                current_hash TEXT NOT NULL,
                block_data TEXT NOT NULL
            )
        """)

        # Tabel program donasi
        connection.execute("""
            CREATE TABLE IF NOT EXISTS programs (
                program_id TEXT PRIMARY KEY,
                program_name TEXT NOT NULL,
                description TEXT,
                target_amount INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT,
                status TEXT NOT NULL DEFAULT 'ACTIVE',
                created_at TEXT NOT NULL
            )
        """)

        # Tabel pengguna
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        # Mencegah UPDATE blok
        connection.execute("""
            CREATE TRIGGER IF NOT EXISTS prevent_blocks_update
            BEFORE UPDATE ON blocks
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Blok blockchain tidak boleh diubah.'
                );
            END;
        """)

        # Mencegah DELETE blok
        connection.execute("""
            CREATE TRIGGER IF NOT EXISTS prevent_blocks_delete
            BEFORE DELETE ON blocks
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Blok blockchain tidak boleh dihapus.'
                );
            END;
        """)

        # Mengganti trigger append jika sudah tersedia
        connection.execute("""
            DROP TRIGGER IF EXISTS enforce_block_append
        """)

        # Perlindungan urutan dan hubungan blok
        connection.execute("""
            CREATE TRIGGER enforce_block_append
            BEFORE INSERT ON blocks
            BEGIN

                -- Index tidak boleh negatif
                SELECT CASE
                    WHEN NEW.block_index < 0
                    THEN RAISE(
                        ABORT,
                        'Index blok tidak boleh negatif.'
                    )
                END;

                -- Setiap blok harus berurutan
                SELECT CASE
                    WHEN NEW.block_index != (
                        SELECT COALESCE(MAX(block_index), -1) + 1
                        FROM blocks
                    )
                    THEN RAISE(
                        ABORT,
                        'Urutan blok tidak sesuai.'
                    )
                END;

                -- Memeriksa Genesis Block
                SELECT CASE
                    WHEN NEW.block_index = 0
                    AND (
                        NEW.transaction_id != 'GENESIS'
                        OR NEW.transaction_type != 'GENESIS'
                        OR NEW.program_id != 'SYSTEM'
                        OR NEW.amount != 0
                        OR NEW.previous_hash !=
                        '0000000000000000000000000000000000000000000000000000000000000000'
                    )
                    THEN RAISE(
                        ABORT,
                        'Genesis Block tidak valid.'
                    )
                END;

                -- Genesis tidak boleh dibuat kembali
                SELECT CASE
                    WHEN NEW.block_index > 0
                    AND (
                        NEW.transaction_type = 'GENESIS'
                        OR NEW.transaction_id = 'GENESIS'
                    )
                    THEN RAISE(
                        ABORT,
                        'Genesis Block tidak boleh dibuat ulang.'
                    )
                END;

                -- Previous hash harus sesuai dengan blok terakhir
                SELECT CASE
                    WHEN NEW.block_index > 0
                    AND NEW.previous_hash != (
                        SELECT current_hash
                        FROM blocks
                        ORDER BY block_index DESC
                        LIMIT 1
                    )
                    THEN RAISE(
                        ABORT,
                        'Previous hash tidak sesuai.'
                    )
                END;

            END;
        """)


        # Tabel pencegahan transaksi ganda
        connection.execute("""
            CREATE TABLE IF NOT EXISTS transaction_idempotency (
                idempotency_key TEXT PRIMARY KEY,
                block_index INTEGER NOT NULL UNIQUE,
                transaction_id TEXT NOT NULL UNIQUE,
                request_fingerprint TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


        connection.commit()

    finally:
        connection.close()


# ==================================================
# VERIFIKASI HASH BLOK
# ==================================================

def verify_block_hash(block):
    """Memeriksa struktur dan hash sebelum blok disimpan."""

    if not isinstance(block, dict):
        raise ValueError("Data blok tidak valid.")

    required_block_fields = {
        "block_index",
        "timestamp",
        "transaction",
        "previous_hash",
        "current_hash"
    }

    if not required_block_fields.issubset(block.keys()):
        raise ValueError("Struktur blok tidak lengkap.")

    index = block["block_index"]

    if (
        not isinstance(index, int)
        or isinstance(index, bool)
        or index < 0
    ):
        raise ValueError("Index blok tidak valid.")

    if not isinstance(block["timestamp"], str):
        raise ValueError("Timestamp blok tidak valid.")

    if (
        not isinstance(block["previous_hash"], str)
        or len(block["previous_hash"]) != 64
    ):
        raise ValueError("Previous hash tidak valid.")

    transaction = block["transaction"]

    if not isinstance(transaction, dict):
        raise ValueError("Data transaksi tidak valid.")

    required_transaction_fields = {
        "transaction_id",
        "program_id",
        "actor_id",
        "actor_role",
        "transaction_type",
        "amount",
        "counterparty_alias",
        "description"
    }

    if not required_transaction_fields.issubset(
        transaction.keys()
    ):
        raise ValueError("Data transaksi tidak lengkap.")

    # Memeriksa nominal
    amount = transaction["amount"]

    if (
        not isinstance(amount, int)
        or isinstance(amount, bool)
        or amount < 0
    ):
        raise ValueError("Nominal transaksi tidak valid.")

    # Memeriksa Genesis Block
    if index == 0:

        if (
            transaction["transaction_id"] != "GENESIS"
            or transaction["transaction_type"] != "GENESIS"
            or transaction["program_id"] != "SYSTEM"
            or amount != 0
            or block["previous_hash"] != "0" * 64
        ):
            raise ValueError("Genesis Block tidak valid.")

    else:

        if (
            transaction["transaction_type"]
            not in {"DONATION", "DISBURSEMENT"}
            or amount <= 0
        ):
            raise ValueError("Transaksi blok tidak valid.")

        if (
            transaction["transaction_type"] == "DONATION"
            and transaction["actor_role"] != "ADMIN"
        ):
            raise ValueError("Peran pencatat donasi tidak valid.")

        if (
            transaction["transaction_type"] == "DISBURSEMENT"
            and transaction["actor_role"] != "PETUGAS"
        ):
            raise ValueError("Peran pencatat penyaluran tidak valid.")

    # Menghitung ulang hash
    block_data = {
        key: value
        for key, value in block.items()
        if key != "current_hash"
    }

    encoded_data = json.dumps(
        block_data,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    ).encode("utf-8")

    expected_hash = hashlib.sha256(
        encoded_data
    ).hexdigest()

    if block.get("current_hash") != expected_hash:
        raise ValueError(
            "Hash blok tidak sesuai. Penyimpanan ditolak."
        )

    return True


# ==================================================
# PENYIMPANAN BLOCKCHAIN
# ==================================================



def save_block(
    block,
    db_path=None,
    idempotency_key=None,
    request_fingerprint=None
):
    """
    Menyimpan blok dan kunci transaksi secara atomik.
    """

    # Memeriksa validitas hash sebelum penyimpanan
    verify_block_hash(block)

    # Memeriksa kunci transaksi
    if idempotency_key is not None:

        if (
            not isinstance(idempotency_key, str)
            or not idempotency_key.strip()
        ):
            raise ValueError("Idempotency key tidak valid.")

        if (
            not isinstance(request_fingerprint, str)
            or not request_fingerprint
        ):
            raise ValueError(
                "Fingerprint transaksi wajib tersedia."
            )

        idempotency_key = idempotency_key.strip()

    transaction = block["transaction"]

    block_json = json.dumps(
        block,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    )

    connection = get_connection(db_path)

    try:

        # Memulai transaksi database
        connection.execute("BEGIN IMMEDIATE")

        # Menyimpan blok blockchain
        connection.execute("""
            INSERT INTO blocks (
                block_index,
                transaction_id,
                program_id,
                transaction_type,
                amount,
                timestamp,
                previous_hash,
                current_hash,
                block_data
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            block["block_index"],
            transaction["transaction_id"],
            transaction["program_id"],
            transaction["transaction_type"],
            transaction["amount"],
            block["timestamp"],
            block["previous_hash"],
            block["current_hash"],
            block_json
        ))

        # Menyimpan identitas permintaan jika tersedia
        if idempotency_key is not None:

            connection.execute("""
                INSERT INTO transaction_idempotency (
                    idempotency_key,
                    block_index,
                    transaction_id,
                    request_fingerprint
                )
                VALUES (?, ?, ?, ?)
            """, (
                idempotency_key,
                block["block_index"],
                transaction["transaction_id"],
                request_fingerprint
            ))

        # Menyimpan seluruh perubahan
        connection.commit()

    except Exception:

        # Membatalkan seluruh perubahan jika terjadi kesalahan
        connection.rollback()
        raise

    finally:
        connection.close()




# ==================================================
# PENGELOLAAN PROGRAM DONASI
# ==================================================

def create_program(
    program_name,
    description,
    target_amount,
    start_date,
    end_date=None,
    db_path=None
):
    """Membuat program donasi baru."""

    if (
        not isinstance(program_name, str)
        or not program_name.strip()
    ):
        raise ValueError("Nama program wajib diisi.")

    if (
        not isinstance(target_amount, int)
        or isinstance(target_amount, bool)
        or target_amount <= 0
    ):
        raise ValueError("Target donasi harus lebih dari nol.")

    if not isinstance(start_date, str):
        raise ValueError("Tanggal mulai tidak valid.")

    try:
        parsed_start = date.fromisoformat(start_date)
    except ValueError:
        raise ValueError("Format tanggal mulai harus YYYY-MM-DD.")

    if description is not None and not isinstance(description, str):
        raise ValueError("Deskripsi harus berupa teks.")

    if end_date is not None:

        if not isinstance(end_date, str):
            raise ValueError("Tanggal berakhir tidak valid.")

        try:
            parsed_end = date.fromisoformat(end_date)
        except ValueError:
            raise ValueError("Format tanggal berakhir harus YYYY-MM-DD.")

        if parsed_end < parsed_start:
            raise ValueError(
                "Tanggal berakhir tidak boleh lebih awal dari tanggal mulai."
            )

    program_id = "PRG-" + uuid.uuid4().hex[:8].upper()

    connection = get_connection(db_path)

    try:

        connection.execute("""
            INSERT INTO programs (
                program_id,
                program_name,
                description,
                target_amount,
                start_date,
                end_date,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (
            program_id,
            program_name.strip(),
            description or "",
            target_amount,
            start_date,
            end_date,
            "ACTIVE"
        ))

        connection.commit()

    finally:
        connection.close()

    return program_id


def get_programs(db_path=None):
    """Mengambil seluruh program donasi."""

    connection = get_connection(db_path)

    try:

        rows = connection.execute("""
            SELECT *
            FROM programs
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_program(program_id, db_path=None):
    """Mengambil satu program berdasarkan ID."""

    connection = get_connection(db_path)

    try:

        row = connection.execute("""
            SELECT *
            FROM programs
            WHERE program_id = ?
        """, (program_id,)).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


# ==================================================
# PENGELOLAAN PENGGUNA
# ==================================================

def create_user(
    full_name,
    username,
    password,
    role,
    db_path=None
):
    """Membuat akun dengan password hash PBKDF2."""

    role = str(role).strip().upper()

    if role not in {"ADMIN", "PETUGAS"}:
        raise ValueError("Peran pengguna tidak valid.")

    if not all([
        isinstance(full_name, str) and full_name.strip(),
        isinstance(username, str) and username.strip(),
        isinstance(password, str) and len(password) >= 8
    ]):
        raise ValueError(
            "Nama, username, dan password minimal 8 karakter wajib diisi."
        )

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    user_id = "USR-" + uuid.uuid4().hex[:8].upper()

    connection = get_connection(db_path)

    try:

        connection.execute("""
            INSERT INTO users (
                user_id,
                full_name,
                username,
                password_salt,
                password_hash,
                role
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            full_name.strip(),
            username.strip(),
            salt.hex(),
            password_hash.hex(),
            role
        ))

        connection.commit()

    finally:
        connection.close()

    return user_id


def get_user_by_username(username, db_path=None):
    """Mengambil akun berdasarkan username."""

    connection = get_connection(db_path)

    try:

        row = connection.execute("""
            SELECT *
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def authenticate_user(username, password, db_path=None):
    """Memeriksa username dan password."""

    user = get_user_by_username(username, db_path)

    if not user or not isinstance(password, str):
        return None

    salt = bytes.fromhex(user["password_salt"])

    attempted_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    stored_hash = bytes.fromhex(user["password_hash"])

    if not hmac.compare_digest(
        attempted_hash,
        stored_hash
    ):
        return None

    return {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "username": user["username"],
        "role": user["role"]
    }


def get_user_count(db_path=None):
    """Menghitung jumlah akun pengguna."""

    connection = get_connection(db_path)

    try:

        result = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()

        return result[0]

    finally:
        connection.close()


def get_users(db_path=None):
    """Mengambil daftar pengguna tanpa password."""

    connection = get_connection(db_path)

    try:

        rows = connection.execute("""
            SELECT user_id, full_name, username, role
            FROM users
            ORDER BY full_name
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def audit_block_storage(db_path=None):
    """
    Memeriksa kesesuaian data blok di SQLite
    dengan data transaksi di dalam block_data.
    """

    connection = get_connection(db_path)

    try:

        rows = connection.execute("""
            SELECT
                block_index,
                transaction_id,
                program_id,
                transaction_type,
                amount,
                timestamp,
                previous_hash,
                current_hash,
                block_data
            FROM blocks
            ORDER BY block_index ASC
        """).fetchall()

        if not rows:
            return False, "Database belum memiliki blok."

        previous_current_hash = None

        for expected_index, row in enumerate(rows):

            # Membaca data JSON
            try:
                block = json.loads(row["block_data"])
            except (json.JSONDecodeError, TypeError):
                return False, (
                    f"Data JSON pada blok {expected_index} tidak valid."
                )

            if not isinstance(block, dict):
                return False, (
                    f"Struktur blok {expected_index} tidak valid."
                )

            transaction = block.get("transaction")

            if not isinstance(transaction, dict):
                return False, (
                    f"Transaksi blok {expected_index} tidak valid."
                )

            # Memeriksa kesesuaian indeks
            if (
                row["block_index"] != expected_index
                or block.get("block_index") != expected_index
            ):
                return False, (
                    f"Urutan blok tidak sesuai pada index {expected_index}."
                )

            # Memeriksa kesesuaian kolom database
            comparisons = {
                "transaction_id": transaction.get("transaction_id"),
                "program_id": transaction.get("program_id"),
                "transaction_type": transaction.get("transaction_type"),
                "amount": transaction.get("amount"),
                "timestamp": block.get("timestamp"),
                "previous_hash": block.get("previous_hash"),
                "current_hash": block.get("current_hash")
            }

            for column, block_value in comparisons.items():

                if row[column] != block_value:
                    return False, (
                        f"Data kolom {column} tidak sesuai "
                        f"pada blok {expected_index}."
                    )

            # Memeriksa hubungan previous hash
            if expected_index == 0:

                if row["previous_hash"] != "0" * 64:
                    return False, "Previous hash Genesis Block tidak valid."

            else:

                if row["previous_hash"] != previous_current_hash:
                    return False, (
                        f"Hubungan hash tidak valid pada blok {expected_index}."
                    )

            # Menghitung ulang hash
            try:
                verify_block_hash(block)

            except ValueError as error:
                return False, (
                    f"Integritas blok {expected_index} bermasalah: {error}"
                )

            previous_current_hash = row["current_hash"]

        return True, (
            f"Seluruh {len(rows)} blok memiliki data database "
            "dan hash yang sesuai."
        )

    except sqlite3.Error as error:

        return False, f"Kesalahan database: {error}"

    finally:
        connection.close()


def get_user_by_id(user_id, db_path=None):
    """Mengambil identitas dan peran pengguna berdasarkan ID."""

    connection = get_connection(db_path)

    try:
        row = connection.execute("""
            SELECT user_id, full_name, username, role
            FROM users
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def get_idempotent_block(idempotency_key, db_path=None):
    """Mengambil transaksi yang sudah diproses berdasarkan kuncinya."""

    connection = get_connection(db_path)

    try:

        row = connection.execute("""
            SELECT
                b.block_data,
                r.request_fingerprint
            FROM transaction_idempotency AS r
            JOIN blocks AS b
                ON b.block_index = r.block_index
            WHERE r.idempotency_key = ?
        """, (idempotency_key,)).fetchone()

        if row is None:
            return None

        return {
            "block": json.loads(row["block_data"]),
            "request_fingerprint": row["request_fingerprint"]
        }

    finally:
        connection.close()


def get_block_count(db_path=None):
    """Menghitung jumlah blok dalam database."""

    connection = get_connection(db_path)

    try:
        result = connection.execute(
            "SELECT COUNT(*) FROM blocks"
        ).fetchone()

        return result[0]

    finally:
        connection.close()


def load_blocks(db_path=None):
    """Mengambil seluruh blok blockchain dari database."""

    connection = get_connection(db_path)

    try:
        rows = connection.execute("""
            SELECT block_data
            FROM blocks
            ORDER BY block_index ASC
        """).fetchall()

        return [
            json.loads(row["block_data"])
            for row in rows
        ]

    finally:
        connection.close()
