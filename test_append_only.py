
import sqlite3
from pathlib import Path

from modules.blockchain import Blockchain
from modules.database import (
    initialize_database,
    save_block,
    get_block_count
)


# Database khusus pengujian
TEST_DB = Path("data/donasichain_append_test.db")

# Menghapus database pengujian lama
if TEST_DB.exists():
    TEST_DB.unlink()


# Membuat database dan trigger perlindungan
initialize_database(TEST_DB)

# Membuat Genesis Block
blockchain = Blockchain()
genesis = blockchain.get_chain()[0]

save_block(genesis, TEST_DB)

print("=== PENGUJIAN APPEND-ONLY BLOCKCHAIN ===")

print("Jumlah blok awal:", get_block_count(TEST_DB))


# Menguji UPDATE
print("\n=== PENGUJIAN UPDATE BLOK ===")

connection = sqlite3.connect(TEST_DB)

try:
    connection.execute("""
        UPDATE blocks
        SET amount = 1000000
        WHERE block_index = 0
    """)

    connection.commit()
    print("UPDATE: Diizinkan (tidak sesuai harapan)")

except sqlite3.IntegrityError as error:
    print("UPDATE: Ditolak")
    print("Keterangan:", error)

finally:
    connection.close()


# Menguji DELETE
print("\n=== PENGUJIAN DELETE BLOK ===")

connection = sqlite3.connect(TEST_DB)

try:
    connection.execute("""
        DELETE FROM blocks
        WHERE block_index = 0
    """)

    connection.commit()
    print("DELETE: Diizinkan (tidak sesuai harapan)")

except sqlite3.IntegrityError as error:
    print("DELETE: Ditolak")
    print("Keterangan:", error)

finally:
    connection.close()


# Memastikan blok tetap tersimpan
print("\n=== PEMERIKSAAN DATABASE ===")

print("Jumlah blok akhir:", get_block_count(TEST_DB))
