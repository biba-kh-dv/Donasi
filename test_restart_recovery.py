
from pathlib import Path

from modules.blockchain import Blockchain

from modules.database import (
    initialize_database,
    save_block,
    load_blocks,
    get_block_count,
    create_program,
    audit_block_storage
)

from modules.transactions import (
    record_transaction,
    get_program_summary
)


# ==========================================
# 1. PERSIAPAN DATABASE PENGUJIAN
# ==========================================

TEST_DB = Path("data/donasichain_recovery_test.db")

if TEST_DB.exists():
    TEST_DB.unlink()

initialize_database(TEST_DB)

print("=== PENGUJIAN PEMULIHAN BLOCKCHAIN ===")


# ==========================================
# 2. MEMBUAT GENESIS BLOCK
# ==========================================

blockchain = Blockchain()

genesis_block = blockchain.get_chain()[0]

save_block(genesis_block, TEST_DB)

print("Genesis Block berhasil disimpan.")


# ==========================================
# 3. MEMBUAT PROGRAM DONASI
# ==========================================

program_id = create_program(
    program_name="Program Bantuan Sosial",
    description="Pengujian pemulihan data DonasiChain",
    target_amount=10000000,
    start_date="2026-12-30",
    db_path=TEST_DB
)

print("Program berhasil dibuat:", program_id)


# ==========================================
# 4. MENAMBAHKAN TRANSAKSI DONASI
# ==========================================

record_transaction({
    "program_id": program_id,
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 2000000,
    "counterparty_alias": "Donatur-001",
    "description": "Donasi pertama"
}, TEST_DB)

record_transaction({
    "program_id": program_id,
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 1500000,
    "counterparty_alias": "Donatur-002",
    "description": "Donasi kedua"
}, TEST_DB)

print("Dua transaksi donasi berhasil disimpan.")


# ==========================================
# 5. MENAMBAHKAN TRANSAKSI PENYALURAN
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

print("Transaksi penyaluran berhasil disimpan.")


# ==========================================
# 6. SIMULASI MEMBUKA ULANG DATABASE
# ==========================================

print("\n=== SIMULASI PEMUATAN ULANG ===")

# Membuat objek blockchain baru
recovered_blockchain = Blockchain()

# Memuat ulang seluruh blok dari SQLite
recovered_blockchain.chain = load_blocks(TEST_DB)

print(
    "Jumlah blok berhasil dimuat:",
    len(recovered_blockchain.chain)
)


# ==========================================
# 7. VALIDASI BLOCKCHAIN SETELAH PEMUATAN
# ==========================================

print("\n=== VALIDASI BLOCKCHAIN ===")

status, message = recovered_blockchain.validate_chain()

print("Status:", status)
print("Keterangan:", message)


# ==========================================
# 8. AUDIT KESESUAIAN DATA SQLITE
# ==========================================

print("\n=== AUDIT PENYIMPANAN DATABASE ===")

audit_status, audit_message = audit_block_storage(TEST_DB)

print("Status:", audit_status)
print("Keterangan:", audit_message)


# ==========================================
# 9. MEMERIKSA RINGKASAN KEUANGAN
# ==========================================

print("\n=== RINGKASAN SETELAH PEMULIHAN ===")

summary = get_program_summary(program_id, TEST_DB)

print("Total donasi:", summary["total_donation"])
print("Total penyaluran:", summary["total_disbursement"])
print("Saldo tersedia:", summary["balance"])

print("\nJumlah blok dalam database:", get_block_count(TEST_DB))


# ==========================================
# 10. HASIL AKHIR
# ==========================================

print("\n=== HASIL PENGUJIAN ===")

if status and audit_status:
    print("BERHASIL: Data blockchain dapat dipulihkan dan diverifikasi.")
else:
    print("GAGAL: Ditemukan masalah pada data blockchain.")
