
from pathlib import Path

from modules.blockchain import Blockchain
from modules.database import (
    initialize_database,
    save_block,
    get_block_count
)


# Database khusus pengujian
TEST_DB = Path("data/chain_storage_test.db")

# Menghapus database pengujian lama
if TEST_DB.exists():
    TEST_DB.unlink()

# Membuat database dan trigger
initialize_database(TEST_DB)

# Membuat Genesis Block
blockchain = Blockchain()
genesis = blockchain.get_chain()[0]

save_block(genesis, TEST_DB)

print("=== PENGUJIAN URUTAN BLOK ===")
print("Genesis Block berhasil disimpan.")

# Membuat transaksi pertama
block1 = blockchain.add_transaction({
    "program_id": "PRG001",
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 1000000,
    "counterparty_alias": "Donatur-001",
    "description": "Donasi pengujian"
})

save_block(block1, TEST_DB)

print("Block 1 berhasil disimpan.")

# Membuat blok dengan indeks yang salah
invalid_block = dict(block1)

invalid_block["block_index"] = 5
invalid_block["previous_hash"] = block1["current_hash"]
invalid_block["transaction"] = dict(block1["transaction"])
invalid_block["transaction"]["transaction_id"] = "INVALID001"
invalid_block["timestamp"] = "2026-12-30T10:00:00+00:00"

invalid_block["current_hash"] = Blockchain.calculate_hash(
    invalid_block
)

print("\n=== PENGUJIAN BLOK TIDAK BERURUTAN ===")

try:
    save_block(invalid_block, TEST_DB)
    print("Blok tidak valid berhasil masuk (tidak sesuai harapan).")

except Exception as error:
    print("Blok ditolak:", error)

print("\nJumlah blok akhir:", get_block_count(TEST_DB))
