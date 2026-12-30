
from pathlib import Path

from modules.database import (
    initialize_database,
    create_program,
    get_programs,
    create_user,
    authenticate_user
)


# Database khusus pengujian
TEST_DB = Path("data/donasichain_setup_test.db")

if TEST_DB.exists():
    TEST_DB.unlink()


# Membuat database
initialize_database(TEST_DB)

print("=== PENGUJIAN DATABASE ===")
print("Database berhasil dibuat.")


# Membuat program donasi
program_id = create_program(
    program_name="Program Bantuan Sosial",
    description="Penggalangan dana bantuan sosial",
    target_amount=10000000,
    start_date="2026-12-30",
    db_path=TEST_DB
)

print("\n=== PENGUJIAN PROGRAM DONASI ===")
print("ID program:", program_id)
print("Jumlah program:", len(get_programs(TEST_DB)))


# Membuat akun admin
create_user(
    full_name="Administrator DonasiChain",
    username="admin_demo",
    password="Admin12345",
    role="ADMIN",
    db_path=TEST_DB
)

# Membuat akun petugas
create_user(
    full_name="Petugas DonasiChain",
    username="petugas_demo",
    password="Petugas12345",
    role="PETUGAS",
    db_path=TEST_DB
)

print("\n=== PENGUJIAN LOGIN ===")

admin = authenticate_user(
    "admin_demo",
    "Admin12345",
    TEST_DB
)

print("Login admin:", admin["role"] if admin else "Gagal")

petugas = authenticate_user(
    "petugas_demo",
    "Petugas12345",
    TEST_DB
)

print("Login petugas:", petugas["role"] if petugas else "Gagal")


# Menguji password salah
wrong_login = authenticate_user(
    "admin_demo",
    "password_salah",
    TEST_DB
)

print("Password salah:", "Ditolak" if wrong_login is None else "Diterima")
