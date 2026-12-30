
from modules.blockchain import Blockchain


# Membuat blockchain
blockchain = Blockchain()

# Transaksi pertama: Donasi
blockchain.add_transaction({
    "program_id": "PRG001",
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 2000000,
    "counterparty_alias": "Donatur-001",
    "description": "Donasi bantuan sosial"
})

# Transaksi kedua: Donasi
blockchain.add_transaction({
    "program_id": "PRG001",
    "actor_id": "admin-001",
    "actor_role": "ADMIN",
    "transaction_type": "DONATION",
    "amount": 1500000,
    "counterparty_alias": "Donatur-002",
    "description": "Donasi tambahan"
})

# Transaksi ketiga: Penyaluran
blockchain.add_transaction({
    "program_id": "PRG001",
    "actor_id": "petugas-001",
    "actor_role": "PETUGAS",
    "transaction_type": "DISBURSEMENT",
    "amount": 1000000,
    "counterparty_alias": "Penerima-001",
    "description": "Penyaluran bantuan sosial"
})


# Menampilkan blockchain
print("=== BLOCKCHAIN DONASICHAIN ===")

for block in blockchain.get_chain():
    print("\nBlock Index:", block["block_index"])
    print("Jenis:", block["transaction"]["transaction_type"])
    print("Nominal:", block["transaction"]["amount"])
    print("Previous Hash:", block["previous_hash"])
    print("Current Hash:", block["current_hash"])


# Menguji validitas blockchain
print("\n=== PENGUJIAN VALIDASI ===")

status, message = blockchain.validate_chain()

print("Status:", status)
print("Keterangan:", message)


# Menguji manipulasi data
print("\n=== SIMULASI MANIPULASI DATA ===")

blockchain.chain[1]["transaction"]["amount"] = 2500000

status, message = blockchain.validate_chain()

print("Status setelah manipulasi:", status)
print("Keterangan:", message)
