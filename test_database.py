
from pathlib import Path

from modules.blockchain import Blockchain
from modules.database import (
    initialize_database,
    save_block,
    load_blocks,
    get_block_count
)


# Menggunakan database khusus pengujian
TEST_DB = Path("data/donasichain_test.db")

# Menghapus database pengujian lama jika tersedia
if TEST_DB.exists():
    TEST_DB.unlink()


# Membuat tabel database
initialize_database(TEST_DB)

# Membuat blockchain
blockchain = Blockchain()

# Menyimpan Genesis Block
for block in blockchain.get_chain():
    save_block(block, TEST_DB)


# Menambahkan transaksi donasi pertama
block = blockchain.add_transaction({
    "program_id": "PRG001",
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 2000000,
    "counterparty_alias": "Donatur-001",
    "description": "Donasi bantuan sosial"
})

save_block(block, TEST_DB)


# Menambahkan transaksi donasi kedua
block = blockchain.add_transaction({
    "program_id": "PRG001",
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 1500000,
    "counterparty_alias": "Donatur-002",
    "description": "Donasi tambahan"
})

save_block(block, TEST_DB)


# Menambahkan transaksi penyaluran
block = blockchain.add_transaction({
    "program_id": "PRG001",
    "actor_id": "petugas-001",
    "actor_role": "PETUGAS",
    "transaction_type": "DISBURSEMENT",
    "amount": 1000000,
    "counterparty_alias": "Penerima-001",
    "description": "Penyaluran bantuan sosial"
})

save_block(block, TEST_DB)


# Membaca kembali data dari database
restored_chain = load_blocks(TEST_DB)


# Memeriksa blockchain setelah dimuat kembali
restored_blockchain = Blockchain()
restored_blockchain.chain = restored_chain

status, message = restored_blockchain.validate_chain()


# Menampilkan hasil pengujian
print("=== PENGUJIAN DATABASE DONASICHAIN ===")

print("Jumlah blok tersimpan:", get_block_count(TEST_DB))

print("Jumlah blok yang dimuat:", len(restored_chain))

print("\n=== VALIDASI SETELAH PEMUATAN ULANG ===")
print("Status:", status)
print("Keterangan:", message)

print("\n=== RINGKASAN TRANSAKSI ===")

for block in restored_chain:
    transaction = block["transaction"]

    print(
        block["block_index"],
        transaction["transaction_type"],
        transaction["amount"]
    )
