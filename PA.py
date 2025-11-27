import os
import json
import random
import time
import sys
from datetime import datetime
from tabulate import tabulate

# --------------------- CONFIG / FILES ---------------------
DATA_DIR = "testing"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
FLIGHTS_FILE = os.path.join(DATA_DIR, "flights.json")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.json")

# --------------------- UTILITY ---------------------
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def pause(msg="\nTekan ENTER untuk melanjutkan..."):
    input(msg)

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_json(default):
    try:
        with open(default, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        with open(default, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=2, ensure_ascii=False)
        return default
    except Exception:
        return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

ensure_data_dir()

# --------------------- DEFAULT DATA (if files empty) ---------------------
default_users = [
    {"username": "admin", "password": "admin123", "role": "admin", "name": "Administrator"}
]

default_flights = [
    {
        "id": "FL1001",
        "maskapai": "Garuda Indonesia",
        "asal": "Jakarta (CGK)",
        "tujuan": "Bali (DPS)",
        "tanggal": "2025-12-01",
        "jam": "08:00",
        "kelas_tersedia": ["Economy", "Business"],
        "harga_base": 1500000,
        "kuota": {"Economy": 50, "Business": 10, "First": 0}
    },
    {
        "id": "FL1002",
        "maskapai": "Lion Air",
        "asal": "Surabaya (SUB)",
        "tujuan": "Medan (KNO)",
        "tanggal": "2025-12-05",
        "jam": "13:30",
        "kelas_tersedia": ["Economy", "Business"],
        "harga_base": 1200000,
        "kuota": {"Economy": 60, "Business": 8, "First": 0}
    }
]

default_bookings = []

# Load data (will create files with defaults if missing/corrupt)
users = load_json(USERS_FILE)
flights = load_json(FLIGHTS_FILE)
bookings = load_json(BOOKINGS_FILE)

# --------------------- FORMATTING & UI EFFECTS ---------------------
# ANSI color codes (works in many terminals)
COLORS = {
    "reset": "\033[0m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[97m",
    "bold": "\033[1m"
}

def color_text(text, color=None):
    if not color or color not in COLORS:
        return text
    return f"{COLORS[color]}{text}{COLORS['reset']}"

def type_print(text, delay=0.004, color=None, end="\n"):
    """
    Print text with typewriter effect (one character at a time).
    Keep delay small for reasonable speed; adjust delay param if needed.
    """
    if color and color in COLORS:
        sys.stdout.write(COLORS[color])
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(delay)
    if color and color in COLORS:
        sys.stdout.write(COLORS["reset"])
    sys.stdout.write(end)
    sys.stdout.flush()

def format_currency(n):
    try:
        return f"Rp{int(n):,}"
    except Exception:
        return str(n)

# --------------------- HELPERS ---------------------
def gen_booking_code():
    return "BK" + str(random.randint(10000, 99999))

def gen_seat(used_seats=None):
    used_seats = used_seats or set()
    for _ in range(100):
        seat = f"{random.randint(1,30)}{random.choice(['A','B','C','D','E','F'])}"
        if seat not in used_seats:
            return seat
    return "00A"

def find_user(username):
    return next((u for u in users if u.get("username") == username), None)

CLASS_MULTIPLIER = {
    "Economy": 1.0,
    "Business": 1.5,
    "First": 2.0
}

# --------------------- MAIN FEATURES (EXISTING) ---------------------
def show_flights():
    clear()
    type_print("=== DAFTAR JADWAL PENERBANGAN ===", color="cyan")
    if not flights:
        type_print(color_text("Belum ada jadwal penerbangan.", "yellow"))
        pause()
        return
    table = []
    for i, f in enumerate(flights, start=1):
        kelas = ", ".join(f.get("kelas_tersedia", []))
        table.append([
            i,
            f.get("id"),
            f.get("maskapai"),
            f.get("asal"),
            f.get("tujuan"),
            f.get("tanggal"),
            f.get("jam"),
            kelas,
            format_currency(f.get("harga_base"))
        ])
    print(tabulate(table,
                   headers=["No", "ID", "Maskapai", "Asal", "Tujuan", "Tanggal", "Jam", "Kelas Tersedia", "Harga Base"],
                   tablefmt="fancy_grid"))
    pause()

def show_bookings(all_bookings, title="DATA PEMESANAN"):
    clear()
    type_print(f"=== {title} ===", color="cyan")
    if not all_bookings:
        type_print(color_text("Belum ada data.", "yellow"))
        pause()
        return
    table = []
    for i,b in enumerate(all_bookings, start=1):
        table.append([
            i,
            b.get("booking_code"),
            b.get("username"),
            b.get("maskapai"),
            b.get("flight_id"),
            b.get("kelas"),
            format_currency(b.get("price")),
            b.get("status")
        ])
    print(tabulate(table,
                   headers=["No", "Kode", "User", "Maskapai", "Flight ID", "Kelas", "Harga", "Status"],
                   tablefmt="fancy_grid"))
    pause()

def register_user():
    clear()
    type_print("=== REGISTER USER BARU ===", color="green")
    uname = input("Username: ").strip()
    if not uname:
        type_print(color_text("Username tidak boleh kosong.", "red")); pause(); return
    if find_user(uname):
        type_print(color_text("Username sudah ada. Pilih username lain.", "red")); pause(); return
    pwd = input("Password: ").strip()
    name = input("Nama lengkap (opsional): ").strip() or uname
    users.append({"username": uname, "password": pwd, "role": "user", "name": name})
    save_json(USERS_FILE, users)
    type_print(color_text("Registrasi berhasil! Silakan login.", "green"))
    pause()

def login_user():
    clear()
    type_print("=== LOGIN ===", color="green")
    uname = input("Username: ").strip()
    pwd = input("Password: ").strip()
    user = find_user(uname)
    if not user or user.get("password") != pwd:
        type_print(color_text("Username atau password salah.", "red"))
        pause(); return None
    type_print(color_text(f"Login berhasil — role: {user.get('role').upper()}", "green"))
    pause(); return user

def admin_add_flight():
    clear()
    type_print("=== TAMBAH JADWAL PENERBANGAN (ADMIN) ===", color="magenta")
    try:
        fid = input("ID Penerbangan (mis. FL1003): ").strip() or f"FL{random.randint(1000,9999)}"
        maskapai = input("Nama Maskapai: ").strip()
        asal = input("Asal (kota/kode): ").strip()
        tujuan = input("Tujuan (kota/kode): ").strip()
        tanggal = input("Tanggal (YYYY-MM-DD): ").strip()
        jam = input("Jam (HH:MM): ").strip()
        harga_base = int(input("Harga base (untuk Economy): ").strip())
        kelas_input = input("Kelas tersedia (pisahkan koma, contoh: Economy,Business): ").strip()
        kelas_tersedia = [k.strip().title() for k in kelas_input.split(",") if k.strip()] or ["Economy"]
        kuota = {}
        for k in ["Economy","Business","First"]:
            if k in kelas_tersedia:
                kuota[k] = int(input(f"Kuota untuk {k} (angka): ").strip() or "0")
            else:
                kuota[k] = 0
        flights.append({
            "id": fid,
            "maskapai": maskapai,
            "asal": asal,
            "tujuan": tujuan,
            "tanggal": tanggal,
            "jam": jam,
            "kelas_tersedia": kelas_tersedia,
            "harga_base": harga_base,
            "kuota": kuota
        })
        save_json(FLIGHTS_FILE, flights)
        type_print(color_text("Jadwal berhasil ditambahkan.", "green"))
    except ValueError:
        type_print(color_text("Input angka tidak valid. Gagal menambah jadwal.", "red"))
    except Exception as e:
        type_print(color_text(f"Terjadi error: {e}", "red"))
    pause()

def admin_update_flight():
    clear()
    type_print("=== UBAH JADWAL PENERBANGAN (ADMIN) ===", color="magenta")
    if not flights:
        type_print(color_text("Belum ada jadwal.", "yellow")); pause(); return
    table = []
    for i,f in enumerate(flights, start=1):
        table.append([i, f.get("id"), f.get("maskapai"), f.get("asal"), f.get("tujuan"), f.get("tanggal"), f.get("jam")])
    print(tabulate(table, headers=["No","ID","Maskapai","Asal","Tujuan","Tanggal","Jam"], tablefmt="fancy_grid"))
    try:
        no = int(input("Pilih nomor jadwal untuk diubah: ").strip())
        if not (1 <= no <= len(flights)):
            type_print(color_text("Nomor tidak valid.", "red")); pause(); return
        f = flights[no-1]
        type_print("Kosongkan input untuk mempertahankan nilai lama.")
        f["maskapai"] = input(f"Maskapai [{f['maskapai']}]: ").strip() or f["maskapai"]
        f["asal"] = input(f"Asal [{f['asal']}]: ").strip() or f["asal"]
        f["tujuan"] = input(f"Tujuan [{f['tujuan']}]: ").strip() or f["tujuan"]
        f["tanggal"] = input(f"Tanggal [{f['tanggal']}]: ").strip() or f["tanggal"]
        f["jam"] = input(f"Jam [{f['jam']}]: ").strip() or f["jam"]
        harga_in = input(f"Harga base [{f['harga_base']}]: ").strip()
        if harga_in:
            f["harga_base"] = int(harga_in)
        kelas_in = input(f"Kelas tersedia (comma) [{', '.join(f.get('kelas_tersedia',[]))}]: ").strip()
        if kelas_in:
            kelas_tersedia = [k.strip().title() for k in kelas_in.split(",") if k.strip()]
            f["kelas_tersedia"] = kelas_tersedia
            for k in ["Economy","Business","First"]:
                if k in kelas_tersedia:
                    q = input(f"Kuota untuk {k} (current {f.get('kuota',{}).get(k,0)}): ").strip()
                    if q:
                        f.setdefault("kuota", {})[k] = int(q)
                else:
                    f.setdefault("kuota", {})[k] = 0
        save_json(FLIGHTS_FILE, flights)
        type_print(color_text("Jadwal berhasil diperbarui.", "green"))
    except ValueError:
        type_print(color_text("Input tidak valid.", "red"))
    except Exception as e:
        type_print(color_text(f"Error: {e}", "red"))
    pause()

def admin_delete_flight():
    clear()
    type_print("=== HAPUS JADWAL (ADMIN) ===", color="magenta")
    if not flights:
        type_print(color_text("Belum ada jadwal.", "yellow")); pause(); return
    show_flights_brief()
    try:
        no = int(input("Pilih nomor jadwal yang akan dihapus: ").strip())
        if 1 <= no <= len(flights):
            removed = flights.pop(no-1)
            save_json(FLIGHTS_FILE, flights)
            type_print(color_text(f"Jadwal dihapus: {removed.get('id')}", "green"))
        else:
            type_print(color_text("Nomor tidak valid.", "red"))
    except Exception:
        type_print(color_text("Input error.", "red"))
    pause()

def admin_view_and_approve():
    clear()
    type_print("=== PEMESANAN PENDING (ADMIN) ===", color="cyan")
    pending = [b for b in bookings if b.get("status") == "Pending"]
    if not pending:
        type_print(color_text("Tidak ada pemesanan pending.", "yellow")); pause(); return
    table = []
    for i,b in enumerate(pending, start=1):
        table.append([i, b.get("booking_code"), b.get("username"), b.get("flight_id"), b.get("maskapai"), b.get("kelas"), format_currency(b.get("price"))])
    print(tabulate(table, headers=["No","Kode","User","Flight ID","Maskapai","Kelas","Harga"], tablefmt="fancy_grid"))
    try:
        no = int(input("Pilih nomor untuk approve (atau 0 untuk kembali): ").strip())
        if no == 0:
            return
        if 1 <= no <= len(pending):
            b = pending[no-1]
            flight = next((f for f in flights if f.get("id") == b.get("flight_id")), None)
            if flight is None:
                type_print(color_text("Flight tidak ditemukan. Batalkan pemesanan terlebih dahulu.", "red")); pause(); return
            kelas = b.get("kelas")
            kuota_left = flight.get("kuota", {}).get(kelas, 0)
            if kuota_left <= 0:
                type_print(color_text(f"Kuota untuk kelas {kelas} habis! Tidak bisa approve.", "red")); pause(); return
            b["status"] = "Approved"
            b["approved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            b["approved_by"] = "admin"
            used_seats = {bo.get("seat") for bo in bookings if bo.get("flight_id")==flight.get("id") and bo.get("seat")}
            b["seat"] = gen_seat(used_seats)
            flight["kuota"][kelas] = kuota_left - 1
            save_json(BOOKINGS_FILE, bookings)
            save_json(FLIGHTS_FILE, flights)
            type_print(color_text("Pemesanan approved — mencetak struk...", "green"))
            try:
                print_and_save_ticket(b)
                type_print(color_text("Struk berhasil dicetak.", "green"))
            except Exception as e:
                type_print(color_text(f"Gagal mencetak struk: {e}", "red"))
        else:
            type_print(color_text("Nomor tidak valid.", "red"))
    except Exception:
        type_print(color_text("Input error.", "red"))
    pause()

# --------------------- NEW: Admin can delete bookings ---------------------
def admin_delete_booking():
    clear()
    type_print("=== HAPUS PEMESANAN (ADMIN) ===", color="magenta")
    if not bookings:
        type_print(color_text("Belum ada pemesanan.", "yellow")); pause(); return
    table = []
    for i,b in enumerate(bookings, start=1):
        table.append([i, b.get("booking_code"), b.get("username"), b.get("flight_id"), b.get("kelas"), b.get("status")])
    print(tabulate(table, headers=["No","Kode","User","Flight ID","Kelas","Status"], tablefmt="fancy_grid"))
    try:
        no = int(input("Pilih nomor pemesanan yang akan dihapus (0 batal): ").strip())
        if no == 0:
            return
        if 1 <= no <= len(bookings):
            removed = bookings.pop(no-1)
            # If booking was Approved, restore kuota
            if removed.get("status") == "Approved":
                flight = next((f for f in flights if f.get("id") == removed.get("flight_id")), None)
                if flight:
                    flight.setdefault("kuota", {})
                    flight["kuota"][removed.get("kelas")] = flight["kuota"].get(removed.get("kelas"),0) + 1
                    save_json(FLIGHTS_FILE, flights)
            save_json(BOOKINGS_FILE, bookings)
            type_print(color_text(f"Pemesanan {removed.get('booking_code')} berhasil dihapus.", "green"))
        else:
            type_print(color_text("Nomor tidak valid.", "red"))
    except Exception:
        type_print(color_text("Input error.", "red"))
    pause()

def show_flights_brief():
    if not flights:
        type_print(color_text("Belum ada jadwal.", "yellow"))
        return
    table=[]
    for i,f in enumerate(flights, start=1):
        table.append([i, f.get("id"), f.get("maskapai"), f.get("asal"), f.get("tujuan"), f.get("tanggal"), f.get("jam")])
    print(tabulate(table, headers=["No","ID","Maskapai","Asal","Tujuan","Tanggal","Jam"], tablefmt="fancy_grid"))

def list_flights_and_choose():
    clear()
    type_print("=== PILIH PENERBANGAN ===", color="cyan")
    if not flights:
        type_print(color_text("Belum ada jadwal.", "yellow")); pause(); return None
    table=[]
    for i,f in enumerate(flights, start=1):
        kelas = ", ".join(f.get("kelas_tersedia",[]))
        table.append([i, f.get("id"), f.get("maskapai"), f.get("asal"), f.get("tujuan"), f.get("tanggal"), f.get("jam"), kelas, format_currency(f.get("harga_base"))])
    print(tabulate(table, headers=["No","ID","Maskapai","Asal","Tujuan","Tanggal","Jam","Kelas","HargaBase"], tablefmt="fancy_grid"))
    try:
        no = int(input("Pilih nomor penerbangan (0 batal): ").strip())
        if no == 0: return None
        if 1 <= no <= len(flights):
            return flights[no-1]
        type_print(color_text("Nomor tidak valid.", "red"))
    except Exception:
        type_print(color_text("Input salah.", "red"))
    pause(); return None

def user_book_ticket(current_user):
    flight = list_flights_and_choose()
    if not flight:
        return
    type_print("\nKelas tersedia: " + ", ".join(flight.get("kelas_tersedia",[])), color="cyan")
    type_print("1. Economy (×1)", color="cyan")
    type_print("2. Business (×1.5)", color="cyan")
    type_print("3. First (×2)", color="cyan")
    choice = input("Pilih kelas (1-3): ").strip()
    if choice not in ("1","2","3"):
        type_print(color_text("Pilihan kelas tidak valid.", "red")); pause(); return
    kelas_map = {"1":"Economy","2":"Business","3":"First"}
    kelas = kelas_map[choice]
    if kelas not in flight.get("kelas_tersedia",[]):
        type_print(color_text(f"Kelas {kelas} tidak tersedia untuk penerbangan ini.", "red")); pause(); return
    kuota_left = flight.get("kuota",{}).get(kelas,0)
    if kuota_left <= 0:
        type_print(color_text(f"Maaf, kuota untuk kelas {kelas} habis.", "red")); pause(); return
    multiplier = CLASS_MULTIPLIER.get(kelas, 1.0)
    price = int(flight.get("harga_base",0) * multiplier)
    booking = {
        "booking_code": gen_booking_code(),
        "username": current_user.get("username"),
        "flight_id": flight.get("id"),
        "maskapai": flight.get("maskapai"),
        "kelas": kelas,
        "price": price,
        "status": "Pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    bookings.append(booking)
    save_json(BOOKINGS_FILE, bookings)
    type_print(color_text(f"Booking dibuat dengan kode {booking['booking_code']}. Harga: {format_currency(price)}. Status: Pending.", "green"))
    pause()

def user_view_history(current_user):
    user_bookings = [b for b in bookings if b.get("username")==current_user.get("username")]
    show_bookings(user_bookings, title=f"RIWAYAT PEMESANAN ({current_user.get('username')})")

def user_cancel_booking(current_user):
    user_bookings = [b for b in bookings if b.get("username")==current_user.get("username")]
    if not user_bookings:
        type_print(color_text("Belum ada pemesanan.", "yellow")); pause(); return
    table = []
    for i,b in enumerate(user_bookings, start=1):
        table.append([i, b.get("booking_code"), b.get("flight_id"), b.get("maskapai"), b.get("kelas"), format_currency(b.get("price")), b.get("status")])
    print(tabulate(table, headers=["No","Kode","FlightID","Maskapai","Kelas","Harga","Status"], tablefmt="fancy_grid"))
    try:
        no = int(input("Pilih nomor booking yang ingin dibatalkan (0 batal): ").strip())
        if no == 0:
            return
        if 1 <= no <= len(user_bookings):
            b = user_bookings[no-1]
            if b.get("status") == "Approved":
                flight = next((f for f in flights if f.get("id") == b.get("flight_id")), None)
                if flight:
                    flight.setdefault("kuota", {})
                    flight["kuota"][b.get("kelas")] = flight["kuota"].get(b.get("kelas"),0) + 1
                    save_json(FLIGHTS_FILE, flights)
            bookings.remove(b)
            save_json(BOOKINGS_FILE, bookings)
            type_print(color_text("Booking dibatalkan dan dihapus.", "green"))
        else:
            type_print(color_text("Nomor tidak valid.", "red"))
    except Exception:
        type_print(color_text("Input error.", "red"))
    pause()

def print_and_save_ticket(booking):
    ensure_data_dir()
    code = booking.get("booking_code")
    fname = os.path.join(DATA_DIR, f"ticket_{code}.txt")
    with open(fname, "w", encoding="utf-8") as f:
        f.write("=== STRUK / TIKET PEMESANAN PESAWAT ===\n")
        f.write(f"Booking Code : {booking.get('booking_code')}\n")
        f.write(f"User         : {booking.get('username')}\n")
        f.write(f"Maskapai     : {booking.get('maskapai')}\n")
        f.write(f"Flight ID    : {booking.get('flight_id')}\n")
        f.write(f"Kelas        : {booking.get('kelas')}\n")
        f.write(f"Harga        : {format_currency(booking.get('price'))}\n")
        f.write(f"Status       : {booking.get('status')}\n")
        f.write(f"Seat         : {booking.get('seat','-')}\n")
        f.write(f"Approved At  : {booking.get('approved_at','-')}\n")
        f.write("----------------------------------------\n")
        f.write("Terima kasih telah memesan tiket bersama kami.\n")
    type_print("\n--- TIKET ---", color="cyan")
    type_print(f"Kode : {booking.get('booking_code')}  | Maskapai: {booking.get('maskapai')} | Flight: {booking.get('flight_id')}", color="cyan")
    type_print(f"Kelas : {booking.get('kelas')}  | Seat: {booking.get('seat','-')}  | Harga: {format_currency(booking.get('price'))}", color="cyan")
    type_print(f"File struk disimpan: {fname}", color="green")

# --------------------- NEW: User view approved tickets ---------------------
def user_view_approved_tickets(current_user):
    clear()
    type_print("=== Tiket Anda yang Sudah Di-Approve ===", color="cyan")
    my_approved = [b for b in bookings if b.get("username") == current_user.get("username") and b.get("status") == "Approved"]
    if not my_approved:
        type_print(color_text("Belum ada tiket yang disetujui.", "yellow")); pause(); return
    table = []
    for b in my_approved:
        table.append([b.get("booking_code"), b.get("flight_id"), b.get("maskapai"), b.get("kelas"), format_currency(b.get("price")), b.get("approved_at", "-"), b.get("seat","-")])
    print(tabulate(table, headers=["Kode", "Flight ID", "Maskapai", "Kelas", "Harga", "Approved At", "Seat"], tablefmt="fancy_grid"))
    pause()

# --------------------- MENUS ---------------------
def admin_menu_loop(user):
    while True:
        clear()
        type_print(color_text(f"=== ADMIN MENU ({user.get('username')}) ===", "magenta"))
        type_print("1. Lihat semua jadwal", color="cyan")
        type_print("2. Tambah jadwal", color="cyan")
        type_print("3. Ubah jadwal", color="cyan")
        type_print("4. Hapus jadwal", color="cyan")
        type_print("5. Lihat pemesanan (semua)", color="cyan")
        type_print("6. View & Approve pending", color="cyan")
        type_print("7. Hapus pemesanan", color="cyan")   # NEW
        type_print("8. Logout", color="cyan")
        choice = input("Pilih menu: ").strip()
        if choice == "1":
            show_flights()
        elif choice == "2":
            admin_add_flight()
        elif choice == "3":
            admin_update_flight()
        elif choice == "4":
            admin_delete_flight()
        elif choice == "5":
            show_bookings(bookings, title="SEMUA PEMESANAN")
        elif choice == "6":
            admin_view_and_approve()
        elif choice == "7":
            admin_delete_booking()
        elif choice == "8":
            break
        else:
            type_print(color_text("Pilihan tidak valid.", "red"))
            pause()

def user_menu_loop(user):
    while True:
        clear()
        type_print(color_text(f"=== USER MENU ({user.get('username')}) ===", "green"))
        type_print("1. Lihat jadwal penerbangan", color="cyan")
        type_print("2. Pesan tiket", color="cyan")
        type_print("3. Riwayat pemesanan", color="cyan")
        type_print("4. Cancel booking", color="cyan")
        type_print("5. Lihat tiket yang sudah di-approve", color="cyan")  # NEW
        type_print("6. Logout", color="cyan")
        choice = input("Pilih menu: ").strip()
        if choice == "1":
            show_flights()
        elif choice == "2":
            user_book_ticket(user)
        elif choice == "3":
            user_view_history(user)
        elif choice == "4":
            user_cancel_booking(user)
        elif choice == "5":
            user_view_approved_tickets(user)
        elif choice == "6": 
            break
        else:
            type_print(color_text("Pilihan tidak valid.", "red"))
            pause()

# --------------------- START / MAIN ---------------------
def main():
    while True:
        clear()
        type_print("===============================", color="blue")
        type_print("    SISTEM PEMESANAN TIKET PESAWAT    ", color="blue")
        type_print("===============================", color="blue")

        # show available flights briefly (table not type-printed to keep format)
        if flights:
            print()
            type_print("=== Tiket Tersedia Hari Ini ===", color="cyan")
            table = [[f["id"], f["maskapai"], f["asal"], f["tujuan"], f["tanggal"], f["jam"], format_currency(f.get("harga_base"))] for f in flights]
            print(tabulate(table, headers=["ID","Maskapai","Asal","Tujuan","Tanggal","Jam","Harga"], tablefmt="grid"))
            print()

        type_print("1. Login", color="yellow")
        type_print("2. Register", color="yellow")
        type_print("3. Keluar", color="yellow")
        choice = input("Pilih: ").strip()
        if choice == "1":
            user = login_user()
            if user:
                if user.get("role") == "admin":
                    admin_menu_loop(user)
                else:
                    user_menu_loop(user)
        elif choice == "2":
            register_user()
        elif choice == "3":
            clear()
            type_print(color_text("Terima kasih — sampai jumpa!", "green"))
            break
        else:
            type_print(color_text("Pilihan tidak valid.", "red"))
            pause()

