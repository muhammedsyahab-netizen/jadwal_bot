#!/usr/bin/env python3
"""
TELEGRAM JADWAL BOT - Railway Version
Siap deploy ke Railway.app (24/7 otomatis)
"""

import requests
import schedule
import time
from datetime import datetime
import os
import sys
from dotenv import load_dotenv

# Load environment variables dari .env
load_dotenv()

# ============ KONFIGURASI (dari .env) ============
TOKEN_TELEGRAM = os.getenv('TOKEN_TELEGRAM', '')
USER_ID = os.getenv('USER_ID', '')
JADWAL_FILE = os.getenv('JADWAL_FILE', 'jadwal.txt')
JAM_KIRIM = os.getenv('JAM_KIRIM', '07:00')
# ================================================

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
            print("Edit .env dan isi TOKEN_TELEGRAM\n")
            return False
            
        if not self.user_id or self.user_id == "":
            print("❌ USER_ID belum diisi!")
            print("Edit .env dan isi USER_ID\n")
            return False
            
        return True
    
    def baca_jadwal(self):
        """Baca file jadwal"""
        if not os.path.exists(self.jadwal_file):
            print(f"⚠️  File {self.jadwal_file} tidak ditemukan!")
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
        print("(Bot jalan di Railway.app - 24/7 otomatis)\n")
        
        schedule.every().day.at(jam).do(self.kirim_jadwal)
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)
        except KeyboardInterrupt:
            print("\n\n👋 Bot dihentikan.")

def main():
    print("=" * 60)
    print("🤖 TELEGRAM JADWAL BOT - RAILWAY VERSION")
    print("=" * 60 + "\n")
    
    # Setup
    bot = TelegramJadwalBot(TOKEN_TELEGRAM, USER_ID, JADWAL_FILE)
    
    if not bot.cek_setup():
        print("⚠️  SETUP DIPERLUKAN!\n")
        sys.exit(1)
    
    print("✅ Setup valid!\n")
    
    # Test kirim
    print("🧪 Test mengirim pesan pertama...")
    bot.kirim_jadwal()
    
    # Jalankan otomatis
    print("\n" + "=" * 60)
    print("🚀 Bot siap jalan 24/7 di Railway!")
    print("=" * 60)
    
    bot.mulai_otomatis(JAM_KIRIM)

if __name__ == "__main__":
    main()
