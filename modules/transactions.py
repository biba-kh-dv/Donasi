
import hashlib
import json
import sqlite3

from modules.blockchain import Blockchain

from modules.database import (
    initialize_database,
    save_block,
    load_blocks,
    get_program,
    get_user_by_id,
    audit_block_storage,
    get_idempotent_block
)


def calculate_balance(chain, program_id):
    """Menghitung penerimaan, penyaluran, dan saldo program."""

    total_donation = 0
    total_disbursement = 0

    for block in chain:
        transaction = block["transaction"]

        if transaction["program_id"] != program_id:
            continue

        if transaction["transaction_type"] == "DONATION":
            total_donation += transaction["amount"]

        elif transaction["transaction_type"] == "DISBURSEMENT":
            total_disbursement += transaction["amount"]

    return {
        "total_donation": total_donation,
        "total_disbursement": total_disbursement,
        "balance": total_donation - total_disbursement
    }


def create_request_fingerprint(data):
    """Membuat identitas unik berdasarkan isi permintaan."""

    encoded = json.dumps(
        data,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    ).encode("utf-8")

    return hashlib.sha256(encoded).hexdigest()


def record_transaction(
    transaction_data,
    db_path=None,
    idempotency_key=None
):
    """
    Memvalidasi pengguna, program, saldo,
    integritas blockchain, dan transaksi ganda.
    """

    if not isinstance(transaction_data, dict):
        raise ValueError("Data transaksi tidak valid.")

    transaction_type = str(
        transaction_data.get("transaction_type", "")
    ).strip().upper()

    actor_role = str(
        transaction_data.get("actor_role", "")
    ).strip().upper()

    actor_id = transaction_data.get("actor_id")
    program_id = transaction_data.get("program_id")
    amount = transaction_data.get("amount")

    # 1. Validasi jenis transaksi
    if transaction_type not in {"DONATION", "DISBURSEMENT"}:
        raise ValueError("Jenis transaksi tidak valid.")

    # 2. Validasi identitas pengguna
    if not isinstance(actor_id, str) or not actor_id.strip():
        raise ValueError("Identitas pengguna wajib diisi.")

    # 3. Validasi program
    if not isinstance(program_id, str) or not program_id.strip():
        raise ValueError("Program donasi wajib dipilih.")

    # 4. Validasi nominal
    if (
        not isinstance(amount, int)
        or isinstance(amount, bool)
        or amount <= 0
    ):
        raise ValueError("Nominal transaksi harus lebih dari nol.")

    # 5. Validasi idempotency key
    if idempotency_key is not None:

        if (
            not isinstance(idempotency_key, str)
            or not idempotency_key.strip()
        ):
            raise ValueError("Idempotency key tidak valid.")

        idempotency_key = idempotency_key.strip()

    initialize_database(db_path)

    # 6. Verifikasi identitas pengguna dari database
    user = get_user_by_id(actor_id.strip(), db_path)

    if user is None:
        raise ValueError(
            "Akun pencatat tidak ditemukan dalam database."
        )

    actual_role = user["role"].strip().upper()

    if actor_role != actual_role:
        raise ValueError(
            "Peran pengguna tidak sesuai dengan akun terdaftar."
        )

    # 7. Verifikasi hak akses
    if transaction_type == "DONATION" and actual_role != "ADMIN":
        raise ValueError(
            "Hanya ADMIN yang dapat mencatat donasi."
        )

    if transaction_type == "DISBURSEMENT" and actual_role != "PETUGAS":
        raise ValueError(
            "Hanya PETUGAS yang dapat mencatat penyaluran."
        )

    # 8. Validasi alias dan deskripsi
    alias = transaction_data.get("counterparty_alias", "-")
    description = transaction_data.get("description", "")

    if not isinstance(alias, str) or not isinstance(description, str):
        raise ValueError("Alias dan deskripsi harus berupa teks.")

    alias = alias.strip() or "-"
    description = description.strip()

    program_id = program_id.strip()
    actor_id = user["user_id"]

    # 9. Membuat fingerprint permintaan
    request_data = {
        "program_id": program_id,
        "actor_id": actor_id,
        "actor_role": actual_role,
        "transaction_type": transaction_type,
        "amount": amount,
        "counterparty_alias": alias,
        "description": description
    }

    fingerprint = create_request_fingerprint(request_data)

    # 10. Memeriksa apakah permintaan sudah pernah diproses
    if idempotency_key is not None:

        existing = get_idempotent_block(
            idempotency_key,
            db_path
        )

        if existing is not None:

            if existing["request_fingerprint"] != fingerprint:
                raise ValueError(
                    "Kunci transaksi sudah digunakan untuk data berbeda."
                )

            # Mengembalikan blok lama tanpa membuat transaksi baru
            return existing["block"]

    # 11. Memastikan program terdaftar dan aktif
    program = get_program(program_id, db_path)

    if program is None:
        raise ValueError(
            "Program donasi tidak ditemukan dalam database."
        )

    if program["status"] != "ACTIVE":
        raise ValueError(
            "Program donasi tidak aktif. Transaksi ditolak."
        )

    # 12. Memuat blockchain
    existing_chain = load_blocks(db_path)

    if not existing_chain:

        initial_blockchain = Blockchain()
        genesis_block = initial_blockchain.get_chain()[0]

        save_block(genesis_block, db_path)

        existing_chain = load_blocks(db_path)

    # 13. Memeriksa audit database
    audit_status, audit_message = audit_block_storage(db_path)

    if not audit_status:
        raise ValueError(
            "Audit database gagal. Transaksi ditolak: "
            + audit_message
        )

    # 14. Memeriksa validitas blockchain
    blockchain = Blockchain()
    blockchain.chain = existing_chain

    valid, message = blockchain.validate_chain()

    if not valid:
        raise ValueError(
            "Blockchain tidak valid. Transaksi ditolak: "
            + message
        )

    # 15. Menghitung saldo program
    summary = calculate_balance(
        blockchain.chain,
        program_id
    )

    if (
        transaction_type == "DISBURSEMENT"
        and amount > summary["balance"]
    ):
        raise ValueError(
            "Saldo tidak mencukupi untuk melakukan penyaluran."
        )

    # 16. Membuat blok transaksi baru
    new_block = blockchain.add_transaction(request_data)

    # 17. Menyimpan blok beserta idempotency key
    try:

        save_block(
            new_block,
            db_path,
            idempotency_key,
            fingerprint if idempotency_key is not None else None
        )

    except sqlite3.IntegrityError:

        # Memeriksa kemungkinan permintaan yang sama diproses bersamaan
        if idempotency_key is not None:

            existing = get_idempotent_block(
                idempotency_key,
                db_path
            )

            if existing is not None:

                if existing["request_fingerprint"] != fingerprint:
                    raise ValueError(
                        "Kunci transaksi sudah digunakan untuk data berbeda."
                    )

                return existing["block"]

        raise

    return new_block


def get_program_summary(program_id, db_path=None):
    """Mengambil ringkasan keuangan suatu program."""

    chain = load_blocks(db_path)

    summary = calculate_balance(
        chain,
        program_id
    )

    summary["total_transactions"] = sum(
        1
        for block in chain
        if (
            block["transaction"]["program_id"] == program_id
            and block["transaction"]["transaction_type"]
            in {"DONATION", "DISBURSEMENT"}
        )
    )

    return summary
