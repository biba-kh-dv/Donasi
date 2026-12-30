
import sqlite3

from datetime import date
from pathlib import Path

from modules.transactions import (
    record_transaction,
    get_program_summary
)

from modules.database import (
    initialize_database,
    create_program,
    load_blocks,
    get_block_count
)

from modules.blockchain import Blockchain


# ==========================================
# PERSIAPAN DATABASE PENGUJIAN
# ==========================================

TEST_DB = Path("data/donasichain_transactions_test.db")

if TEST_DB.exists():
    TEST_DB.unlink()

initialize_database(TEST_DB)


# Membuat program aktif untuk pengujian
program_id = create_program(
    program_name="Program Bantuan Sosial",
    description="Pengujian sistem DonasiChain",
    target_amount=10000000,
    start_date=date.today().isoformat(),
    db_path=TEST_DB
)

print("=== PENGUJIAN TRANSAKSI DONASICHAIN ===")
print("Program pengujian:", program_id)


# ==========================================
# PENGUJIAN PENERIMAAN DONASI
# ==========================================

record_transaction({
    "program_id": program_id,
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 2000000,
    "counterparty_alias": "Donatur-001",
    "description": "Donasi bantuan sosial"
}, TEST_DB)

print("Donasi pertama berhasil dicatat.")


record_transaction({
    "program_id": program_id,
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 1500000,
    "counterparty_alias": "Donatur-002",
    "description": "Donasi tambahan"
}, TEST_DB)

print("Donasi kedua berhasil dicatat.")


# ==========================================
# PENGUJIAN PENYALURAN
# ==========================================

record_transaction({
    "program_id": program_id,
    "actor_id": "petugas-001",
    "actor_role": "PETUGAS",
    "transaction_type": "DISBURSEMENT",
    "amount": 1000000,
    "counterparty_alias": "Penerima-001",
    "description": "Penyaluran bantuan sosial"
}, TEST_DB)

print("Penyaluran dana berhasil dicatat.")


# ==========================================
# PENGUJIAN RINGKASAN KEUANGAN
# ==========================================

print("\n=== RINGKASAN KEUANGAN ===")

summary = get_program_summary(
    program_id,
    TEST_DB
)

print("Total donasi:", summary["total_donation"])
print("Total penyaluran:", summary["total_disbursement"])
print("Saldo tersedia:", summary["balance"])
print("Jumlah transaksi:", summary["total_transactions"])


# ==========================================
# PENGUJIAN PENYALURAN MELEBIHI SALDO
# ==========================================

print("\n=== PENGUJIAN SALDO TIDAK MENCUKUPI ===")

try:

    record_transaction({
        "program_id": program_id,
        "actor_id": "petugas-001",
        "actor_role": "PETUGAS",
        "transaction_type": "DISBURSEMENT",
        "amount": 3000000,
        "counterparty_alias": "Penerima-002",
        "description": "Percobaan penyaluran"
    }, TEST_DB)

except ValueError as error:

    print("Transaksi ditolak:", error)


# ==========================================
# PENGUJIAN PROGRAM TIDAK TERDAFTAR
# ==========================================

print("\n=== PENGUJIAN PROGRAM TIDAK TERDAFTAR ===")

try:

    record_transaction({
        "program_id": "PRG-TIDAK-ADA",
        "actor_id": "admin-001",
        "actor_role": "ADMIN",
        "transaction_type": "DONATION",
        "amount": 500000,
        "counterparty_alias": "Donatur-003",
        "description": "Uji program tidak terdaftar"
    }, TEST_DB)

except ValueError as error:

    print("Transaksi ditolak:", error)


# ==========================================
# PENGUJIAN PROGRAM TIDAK AKTIF
# ==========================================

print("\n=== PENGUJIAN PROGRAM TIDAK AKTIF ===")

inactive_program = create_program(
    program_name="Program Tidak Aktif",
    description="Program untuk uji status",
    target_amount=5000000,
    start_date=date.today().isoformat(),
    db_path=TEST_DB
)

connection = sqlite3.connect(TEST_DB)

connection.execute("""
    UPDATE programs
    SET status = 'COMPLETED'
    WHERE program_id = ?
""", (inactive_program,))

connection.commit()
connection.close()

try:

    record_transaction({
        "program_id": inactive_program,
        "actor_id": "admin-001",
        "actor_role": "ADMIN",
        "transaction_type": "DONATION",
        "amount": 500000,
        "counterparty_alias": "Donatur-004",
        "description": "Uji program tidak aktif"
    }, TEST_DB)

except ValueError as error:

    print("Transaksi ditolak:", error)


# ==========================================
# PENGUJIAN HAK AKSES
# ==========================================

print("\n=== PENGUJIAN HAK AKSES ===")

try:

    record_transaction({
        "program_id": program_id,
        "actor_id": "admin-001",
        "actor_role": "ADMIN",
        "transaction_type": "DISBURSEMENT",
        "amount": 500000,
        "counterparty_alias": "Penerima-003",
        "description": "Uji hak akses"
    }, TEST_DB)

except ValueError as error:

    print("Transaksi ditolak:", error)


# ==========================================
# VALIDASI BLOCKCHAIN
# ==========================================

print("\n=== VALIDASI BLOCKCHAIN ===")

restored_chain = load_blocks(TEST_DB)

blockchain = Blockchain()
blockchain.chain = restored_chain

status, message = blockchain.validate_chain()

print("Status:", status)
print("Keterangan:", message)

print("\nJumlah blok:", get_block_count(TEST_DB))
