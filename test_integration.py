
from pathlib import Path
from datetime import date

from modules.database import (
    initialize_database,
    create_user,
    authenticate_user,
    create_program,
    load_blocks,
    get_block_count,
    audit_block_storage
)

from modules.transactions import (
    record_transaction,
    get_program_summary
)

from modules.blockchain import Blockchain


# ==========================================
# 1. PERSIAPAN DATABASE
# ==========================================

TEST_DB = Path("data/donasichain_integration_test.db")

if TEST_DB.exists():
    TEST_DB.unlink()

initialize_database(TEST_DB)

print("=== PENGUJIAN INTEGRASI DONASICHAIN ===")
print("Database pengujian berhasil dibuat.")


# ==========================================
# 2. MEMBUAT AKUN PENGGUNA
# ==========================================

admin_id = create_user(
    full_name="Admin Pengujian",
    username="admin_integrasi",
    password="Admin12345",
    role="ADMIN",
    db_path=TEST_DB
)

petugas_id = create_user(
    full_name="Petugas Pengujian",
    username="petugas_integrasi",
    password="Petugas12345",
    role="PETUGAS",
    db_path=TEST_DB
)

admin = authenticate_user(
    "admin_integrasi",
    "Admin12345",
    TEST_DB
)

petugas = authenticate_user(
    "petugas_integrasi",
    "Petugas12345",
    TEST_DB
)

print("\n=== PENGUJIAN LOGIN ===")
print("Login Admin:", "Berhasil" if admin else "Gagal")
print("Login Petugas:", "Berhasil" if petugas else "Gagal")


# ==========================================
# 3. MEMBUAT PROGRAM DONASI
# ==========================================

program_id = create_program(
    program_name="Program Bantuan Sosial",
    description="Program bantuan sosial DonasiChain",
    target_amount=10000000,
    start_date=date.today().isoformat(),
    db_path=TEST_DB
)

print("\n=== PENGUJIAN PROGRAM ===")
print("Program berhasil dibuat:", program_id)


# ==========================================
# 4. PENCATATAN DONASI
# ==========================================

record_transaction({
    "program_id": program_id,
    "actor_id": admin["user_id"],
    "actor_role": admin["role"],
    "transaction_type": "DONATION",
    "amount": 2000000,
    "counterparty_alias": "Donatur-001",
    "description": "Donasi pertama"
}, TEST_DB)

record_transaction({
    "program_id": program_id,
    "actor_id": admin["user_id"],
    "actor_role": admin["role"],
    "transaction_type": "DONATION",
    "amount": 1500000,
    "counterparty_alias": "Donatur-002",
    "description": "Donasi kedua"
}, TEST_DB)

print("\n=== PENGUJIAN DONASI ===")
print("Dua transaksi donasi berhasil dicatat.")


# ==========================================
# 5. PENYALURAN DANA
# ==========================================

record_transaction({
    "program_id": program_id,
    "actor_id": petugas["user_id"],
    "actor_role": petugas["role"],
    "transaction_type": "DISBURSEMENT",
    "amount": 1000000,
    "counterparty_alias": "Penerima-001",
    "description": "Penyaluran bantuan sosial"
}, TEST_DB)

print("\n=== PENGUJIAN PENYALURAN ===")
print("Penyaluran dana berhasil dicatat.")


# ==========================================
# 6. PENGUJIAN PENOLAKAN TRANSAKSI
# ==========================================

print("\n=== PENGUJIAN PENOLAKAN TRANSAKSI ===")

try:

    record_transaction({
        "program_id": program_id,
        "actor_id": petugas["user_id"],
        "actor_role": "ADMIN",
        "transaction_type": "DONATION",
        "amount": 500000,
        "counterparty_alias": "Donatur-003",
        "description": "Uji peran"
    }, TEST_DB)

except ValueError as error:

    print("Transaksi dengan peran tidak sesuai ditolak:", error)


try:

    record_transaction({
        "program_id": program_id,
        "actor_id": petugas["user_id"],
        "actor_role": "PETUGAS",
        "transaction_type": "DISBURSEMENT",
        "amount": 3000000,
        "counterparty_alias": "Penerima-002",
        "description": "Uji saldo"
    }, TEST_DB)

except ValueError as error:

    print("Penyaluran melebihi saldo ditolak:", error)


# ==========================================
# 7. PEMERIKSAAN RINGKASAN KEUANGAN
# ==========================================

print("\n=== RINGKASAN KEUANGAN ===")

summary = get_program_summary(
    program_id,
    TEST_DB
)

print("Total donasi:", summary["total_donation"])
print("Total penyaluran:", summary["total_disbursement"])
print("Saldo tersedia:", summary["balance"])


# ==========================================
# 8. VALIDASI BLOCKCHAIN
# ==========================================

print("\n=== VALIDASI BLOCKCHAIN ===")

chain = load_blocks(TEST_DB)

blockchain = Blockchain()
blockchain.chain = chain

status, message = blockchain.validate_chain()

print("Status:", status)
print("Keterangan:", message)


# ==========================================
# 9. AUDIT DATABASE
# ==========================================

print("\n=== AUDIT DATABASE ===")

audit_status, audit_message = audit_block_storage(TEST_DB)

print("Status:", audit_status)
print("Keterangan:", audit_message)


# ==========================================
# 10. HASIL AKHIR
# ==========================================

print("\n=== HASIL AKHIR PENGUJIAN ===")

print("Jumlah blok:", get_block_count(TEST_DB))

if status and audit_status and summary["balance"] == 2500000:
    print("BERHASIL: Integrasi DonasiChain berjalan dengan baik.")
else:
    print("GAGAL: Periksa kembali komponen sistem.")
