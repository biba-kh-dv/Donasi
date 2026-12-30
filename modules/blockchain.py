
import hashlib
import json
import uuid

from copy import deepcopy
from datetime import datetime, timezone


class Blockchain:

    ZERO_HASH = "0" * 64

    ALLOWED_TRANSACTION_TYPES = {
        "DONATION",
        "DISBURSEMENT"
    }

    def __init__(self):
        self.chain = []
        self.create_genesis_block()

    @staticmethod
    def calculate_hash(block):
        """Menghitung hash SHA-256 dari isi blok."""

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

        return hashlib.sha256(encoded_data).hexdigest()

    def create_genesis_block(self):
        """Membuat blok pertama blockchain."""

        genesis_block = {
            "block_index": 0,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "transaction": {
                "transaction_id": "GENESIS",
                "program_id": "SYSTEM",
                "actor_id": "SYSTEM",
                "actor_role": "SYSTEM",
                "transaction_type": "GENESIS",
                "amount": 0,
                "counterparty_alias": "-",
                "description": "Genesis Block DonasiChain"
            },
            "previous_hash": self.ZERO_HASH
        }

        genesis_block["current_hash"] = self.calculate_hash(
            genesis_block
        )

        self.chain.append(genesis_block)

    def add_transaction(self, transaction_data):
        """Memvalidasi transaksi dan membuat blok baru."""

        if not isinstance(transaction_data, dict):
            raise ValueError(
                "Data transaksi harus berbentuk dictionary."
            )

        transaction_type = str(
            transaction_data.get("transaction_type", "")
        ).strip().upper()

        if transaction_type not in self.ALLOWED_TRANSACTION_TYPES:
            raise ValueError("Jenis transaksi tidak valid.")

        amount = transaction_data.get("amount")

        if (
            not isinstance(amount, int)
            or isinstance(amount, bool)
            or amount <= 0
        ):
            raise ValueError(
                "Nominal harus bilangan bulat positif."
            )

        required_fields = [
            "program_id",
            "actor_id",
            "actor_role"
        ]

        for field in required_fields:

            value = transaction_data.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Kolom {field} wajib diisi."
                )

        alias = transaction_data.get(
            "counterparty_alias", "-"
        )

        description = transaction_data.get(
            "description", ""
        )

        if not isinstance(alias, str):
            raise ValueError("Alias harus berupa teks.")

        if not isinstance(description, str):
            raise ValueError("Deskripsi harus berupa teks.")

        transaction = {
            "transaction_id": uuid.uuid4().hex[:12].upper(),
            "program_id": transaction_data["program_id"].strip(),
            "actor_id": transaction_data["actor_id"].strip(),
            "actor_role": transaction_data["actor_role"].strip().upper(),
            "transaction_type": transaction_type,
            "amount": amount,
            "counterparty_alias": alias.strip() or "-",
            "description": description.strip()
        }

        previous_hash = self.chain[-1]["current_hash"]

        new_block = {
            "block_index": len(self.chain),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "transaction": transaction,
            "previous_hash": previous_hash
        }

        new_block["current_hash"] = self.calculate_hash(
            new_block
        )

        self.chain.append(new_block)

        return deepcopy(new_block)

    def validate_chain(self):
        """
        Memeriksa struktur transaksi, identitas blok,
        previous hash, dan current hash.
        """

        if not isinstance(self.chain, list) or not self.chain:
            return False, "Blockchain kosong atau tidak valid."

        transaction_ids = set()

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

        for index, block in enumerate(self.chain):

            if not isinstance(block, dict):
                return False, f"Struktur blok {index} tidak valid."

            # Memeriksa urutan blok
            if (
                not isinstance(block.get("block_index"), int)
                or isinstance(block.get("block_index"), bool)
                or block["block_index"] != index
            ):
                return False, f"Urutan blok tidak valid pada index {index}."

            # Memeriksa timestamp
            timestamp = block.get("timestamp")

            if not isinstance(timestamp, str) or not timestamp:
                return False, f"Timestamp blok {index} tidak valid."

            try:
                datetime.fromisoformat(timestamp)
            except ValueError:
                return False, f"Format timestamp blok {index} tidak valid."

            # Memeriksa struktur transaksi
            transaction = block.get("transaction")

            if not isinstance(transaction, dict):
                return False, f"Transaksi blok {index} tidak valid."

            if not required_transaction_fields.issubset(
                transaction.keys()
            ):
                return False, f"Data transaksi blok {index} tidak lengkap."

            tx_id = transaction["transaction_id"]
            tx_type = transaction["transaction_type"]
            amount = transaction["amount"]

            # Memeriksa Genesis Block
            if index == 0:

                if (
                    tx_id != "GENESIS"
                    or tx_type != "GENESIS"
                    or amount != 0
                    or transaction["program_id"] != "SYSTEM"
                    or transaction["actor_id"] != "SYSTEM"
                    or transaction["actor_role"] != "SYSTEM"
                    or block.get("previous_hash") != self.ZERO_HASH
                ):
                    return False, "Genesis Block tidak valid."

            else:

                # Memeriksa ID transaksi
                if (
                    not isinstance(tx_id, str)
                    or not tx_id.strip()
                    or tx_id == "GENESIS"
                ):
                    return False, f"ID transaksi blok {index} tidak valid."

                if tx_id in transaction_ids:
                    return False, f"ID transaksi duplikat pada blok {index}."

                # Memeriksa jenis transaksi
                if tx_type not in self.ALLOWED_TRANSACTION_TYPES:
                    return False, f"Jenis transaksi blok {index} tidak valid."

                # Memeriksa nominal transaksi
                if (
                    not isinstance(amount, int)
                    or isinstance(amount, bool)
                    or amount <= 0
                ):
                    return False, f"Nominal blok {index} tidak valid."

                # Memeriksa data wajib
                for field in [
                    "program_id",
                    "actor_id",
                    "actor_role"
                ]:
                    value = transaction[field]

                    if not isinstance(value, str) or not value.strip():
                        return False, (
                            f"Data {field} pada blok {index} tidak valid."
                        )

                if (
                    not isinstance(transaction["counterparty_alias"], str)
                    or not isinstance(transaction["description"], str)
                ):
                    return False, f"Informasi transaksi blok {index} tidak valid."

                transaction_ids.add(tx_id)

            # Memeriksa previous hash
            if index == 0:
                expected_previous_hash = self.ZERO_HASH
            else:
                expected_previous_hash = self.chain[index - 1].get(
                    "current_hash"
                )

            if block.get("previous_hash") != expected_previous_hash:
                return False, (
                    f"Previous hash tidak sesuai pada blok {index}."
                )

            # Memeriksa current hash
            recalculated_hash = self.calculate_hash(block)

            if block.get("current_hash") != recalculated_hash:
                return False, (
                    f"Hash tidak sesuai pada blok {index}."
                )

        return True, "Seluruh struktur blok, transaksi, dan hash valid."

    def get_chain(self):
        """Mengambil salinan blockchain."""

        return deepcopy(self.chain)
