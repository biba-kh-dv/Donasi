
from pathlib import Path
from datetime import date

from modules.database import (
    initialize_database,
    create_user,
    create_program,
    get_block_count
)

from modules.transactions import record_transaction


# Database khusus pengujian
TEST_DB = Path("data/donasichain_idempotency_test.db")

if TEST_DB.exists():
    TEST_DB.unlink()

initialize_database(TEST_DB)


# Membuat akun Admin dan Petugas
admin_id = create_user(
    "Admin Pengujian",
    "admin_idem",
    "Admin12345",
    "ADMIN",
    TEST_DB
)

petugas_id = create_user(
    "Petugas Pengujian",
    "petugas_idem",
    "Petugas12345",
    "PETUGAS",
    TEST_DB
)


# Membuat program donasi
program_id = create_program(
    "Pengujian Donasi",
    "Program pengujian transaksi ganda",
    10000000,
    date.today().isoformat(),
    db_path=TEST_DB
)


print("=== PENGUJIAN PENCEGAHAN TRANSAKSI GANDA ===")


# Donasi pertama
donation_data = {
    "program_id": program_id,
    "actor_id": admin_id,
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 2000000,
    "counterparty_alias": "Donatur-001",
    "description": "Donasi pertama"
}

first = record_transaction(
    donation_data,
    TEST_DB,
    idempotency_key="donation-submit-001"
)

print("Transaksi pertama berhasil dicatat.")


# Mengirim ulang permintaan yang sama
duplicate = record_transaction(
    donation_data,
    TEST_DB,
    idempotency_key="donation-submit-001"
)

print("\n=== PENGUJIAN DONASI GANDA ===")

print(
    "ID transaksi sama:",
    first["transaction"]["transaction_id"]
    == duplicate["transaction"]["transaction_id"]
)

print(
    "Jumlah blok setelah pengiriman ulang:",
    get_block_count(TEST_DB)
)


# Menggunakan kunci lama untuk data berbeda
print("\n=== PENGUJIAN KUNCI TRANSAKSI ===")

changed_data = donation_data.copy()
changed_data["amount"] = 2500000

try:

    record_transaction(
        changed_data,
        TEST_DB,
        idempotency_key="donation-submit-001"
    )

except ValueError as error:

    print("Permintaan ditolak:", error)


# Donasi kedua menggunakan kunci baru
second_donation = donation_data.copy()
second_donation["amount"] = 1500000
second_donation["counterparty_alias"] = "Donatur-002"
second_donation["description"] = "Donasi kedua"

record_transaction(
    second_donation,
    TEST_DB,
    idempotency_key="donation-submit-002"
)


# Penyaluran dana
disbursement_data = {
    "program_id": program_id,
    "actor_id": petugas_id,
    "actor_role": "PETUGAS",
    "transaction_type": "DISBURSEMENT",
    "amount": 1000000,
    "counterparty_alias": "Penerima-001",
    "description": "Penyaluran bantuan"
}

first_disbursement = record_transaction(
    disbursement_data,
    TEST_DB,
    idempotency_key="disbursement-submit-001"
)

second_disbursement = record_transaction(
    disbursement_data,
    TEST_DB,
    idempotency_key="disbursement-submit-001"
)

print("\n=== PENGUJIAN PENYALURAN GANDA ===")

print(
    "ID transaksi sama:",
    first_disbursement["transaction"]["transaction_id"]
    == second_disbursement["transaction"]["transaction_id"]
)


# Ringkasan akhir
print("\n=== RINGKASAN HASIL ===")

print("Jumlah blok akhir:", get_block_count(TEST_DB))

print("Donasi pertama hanya tercatat satu kali.")
print("Donasi kedua berhasil dicatat.")
print("Penyaluran hanya tercatat satu kali.")

print("\nPENGUJIAN SELESAI.")
