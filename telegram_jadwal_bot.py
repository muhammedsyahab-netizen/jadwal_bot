#!/usr/bin/env python3
"""
TELEGRAM JADWAL BOT - Siap pakai dengan Claude Code
Jalankan: claude code telegram_jadwal_bot.py
"""

import requests
import schedule
import time
from datetime import datetime
import os
import sys

# ============ KONFIGURASI ============
TOKEN_TELEGRAM = "8741895308:AAGV-_fILoQK8yeuwHM4uvm13wkKPTxu0ek"
USER_ID = "7157402323"
JADWAL_FILE = "jadwal.txt"
JAM_KIRIM = "07:00"  # Ubah jam pengiriman di sini
# ====================================

class TelegramJadwalBot:
    def __init__(self, token, user_id, jadwal_file):
        self.token = token
        self.user_id = user_id
        self.jadwal_file = jadwal_file
        self.url_api = f"https://api.telegram.org/bot{token}"
        
    def cek_setup(self):
        """Cek apakah token & user_id sudah diisi"""
        if not self.token or self.token == "":
            print("❌ TOKEN_TELEGRAM belum diisi!")
            print("\n📝 Cara mendapatkan token:")
            print("1. Chat @BotFather di Telegram")
            print("2. Ketik /newbot")
            print("3. Ikuti instruksi, nanti dapat token\n")
            return False
            
        if not self.user_id or self.user_id == "":
            print("❌ USER_ID belum diisi!")
            print("\n📝 Cara mendapatkan USER_ID:")
            print("1. Chat bot Anda di Telegram (ketik pesan apa saja)")
            print("2. Buka di browser:")
            print(f"   {self.url_api}/getUpdates")
            print("3. Cari 'chat':{'id': XXXXX}")
            print("4. Angka itu adalah USER_ID Anda\n")
            return False
            
        return True
    
    def baca_jadwal(self):
        """Baca file jadwal"""
        if not os.path.exists(self.jadwal_file):
            print(f"⚠️  File {self.jadwal_file} tidak ditemukan!")
            print("📝 Membuat template jadwal_template.txt...\n")
            self.buat_template()
            return None
            
        try:
            with open(self.jadwal_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            kegiatan = []
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                kegiatan.append(line)
            
            return kegiatan
        except Exception as e:
            print(f"❌ Error baca jadwal: {e}")
            return None
    
    def buat_template(self):
        """Buat file template jadwal"""
        template = """# Format: JAM - KEGIATAN
# Contoh di bawah - sesuaikan dengan jadwal Anda!

08:00 - Bangun tidur & sarapan
09:00 - Belajar Matematika
11:30 - Istirahat
14:00 - Kelas (Jam 2 Siang)
15:30 - Baca materi Claude
17:00 - Deadline tugas submit
19:00 - Makan malam
21:00 - Review & tidur
"""
        try:
            with open('jadwal_template.txt', 'w', encoding='utf-8') as f:
                f.write(template)
            print("✅ File jadwal_template.txt sudah dibuat!")
            print("📝 Edit file ini sesuai jadwal Anda, lalu ubah nama menjadi jadwal.txt\n")
        except Exception as e:
            print(f"❌ Error membuat template: {e}")
    
    def format_pesan(self, kegiatan):
        """Format jadwal menjadi pesan rapi"""
        hari_ini = datetime.now().strftime("%A, %d %B %Y")
        
        pesan = f"""📅 *JADWAL HARI INI*
_{hari_ini}_

"""
        for item in kegiatan:
            pesan += f"⏰ {item}\n"
        
        pesan += f"\n✅ Semangat! Raih hari ini dengan produktif! 💪"
        return pesan
    
    def kirim_pesan(self, pesan):
        """Kirim pesan ke Telegram"""
        data = {
            "chat_id": self.user_id,
            "text": pesan,
            "parse_mode": "Markdown"
        }
        
        try:
            response = requests.post(f"{self.url_api}/sendMessage", data=data, timeout=5)
            if response.status_code == 200:
                print(f"✅ Pesan dikirim! ({datetime.now().strftime('%H:%M:%S')})")
                return True
            else:
                error = response.json()
                print(f"❌ Error: {error.get('description', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def kirim_jadwal(self):
        """Main function - baca & kirim jadwal"""
        print(f"\n📤 Mengirim jadwal... ({datetime.now().strftime('%H:%M:%S')})")
        kegiatan = self.baca_jadwal()
        
        if kegiatan:
            pesan = self.format_pesan(kegiatan)
            self.kirim_pesan(pesan)
        else:
            print("⚠️  Tidak ada kegiatan ditemukan!")
    
    def mulai_otomatis(self, jam):
        """Jalankan bot dengan scheduler otomatis"""
        print(f"\n⏰ Bot akan kirim pesan setiap hari jam {jam}")
        print("(Tekan Ctrl+C untuk berhenti)\n")
        
        schedule.every().day.at(jam).do(self.kirim_jadwal)
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)
        except KeyboardInterrupt:
            print("\n\n👋 Bot dihentikan.")

def main():
    print("=" * 60)
    print("🤖 TELEGRAM JADWAL BOT")
    print("=" * 60 + "\n")
    
    # Setup
    bot = TelegramJadwalBot(TOKEN_TELEGRAM, USER_ID, JADWAL_FILE)
    
    if not bot.cek_setup():
        print("⚠️  SETUP DIPERLUKAN!\n")
        print("Edit bagian KONFIGURASI di atas:")
        print("  TOKEN_TELEGRAM = '...'  (dari BotFather)")
        print("  USER_ID = '...'         (chat ID Anda)\n")
        sys.exit(1)
    
    print("✅ Setup valid!\n")
    
    # Test kirim
    print("🧪 Test mengirim pesan pertama...")
    bot.kirim_jadwal()
    
    # Tanya user - otomatis atau manual?
    print("\n" + "=" * 60)
    print("1️⃣  Jalankan sekali (test)")
    print("2️⃣  Jalankan otomatis setiap hari")
    print("=" * 60)
    
    pilihan = input("\nPilih (1/2): ").strip()
    
    if pilihan == "2":
        bot.mulai_otomatis(JAM_KIRIM)
    else:
        print("✅ Done! Ubah jadwal di jadwal.txt untuk test lagi.")

if __name__ == "__main__":
    main()
