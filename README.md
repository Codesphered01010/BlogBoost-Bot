# Telegram Traffic Bot - Blogger Traffic Generator

Bot Telegram ini dirancang untuk menghasilkan traffic ke URL target (khususnya Blogger/Blogspot) secara otomatis dengan laporan realtime yang dikirimkan langsung ke Telegram Anda.

## 🚀 Fitur Utama
- **Realtime Reporting**: Setiap view yang berhasil atau gagal akan dilaporkan langsung ke Telegram.
- **Proxy Support**: Mendukung penggunaan proxy (HTTP/HTTPS/SOCKS) untuk menghindari pemblokiran IP.
- **User-Agent Rotation**: Menggunakan daftar User-Agent populer secara acak agar traffic terlihat lebih natural.
- **Command Based Control**: Kendalikan bot sepenuhnya melalui chat Telegram.
- **24/7 Operation**: Dirancang untuk berjalan terus-menerus menunggu perintah.

## 🛠 Persiapan
1. Pastikan Anda memiliki Python 3 terinstal.
2. Instal library yang dibutuhkan:
   ```bash
   pip install requests
   ```
3. Edit file `traffic_bot.py` dan masukkan:
   - `BOT_TOKEN`: Token dari @BotFather.
   - `CHAT_ID`: ID chat Telegram Anda (bisa didapat dari @userinfobot).

## 📁 Konfigurasi Proxy (Opsional)
Jika ingin menggunakan proxy, buat file bernama `proxies.txt` di direktori yang sama dengan script ini. Isi file tersebut dengan daftar proxy Anda (satu per baris) dalam format:
- `ip:port`
- `user:pass@ip:port`
- `http://ip:port`

## 🕹 Cara Penggunaan
1. Jalankan script:
   ```bash
   python3 traffic_bot.py
   ```
2. Buka Telegram dan cari bot Anda.
3. Gunakan perintah berikut untuk mengontrol:

| Perintah | Deskripsi |
| :--- | :--- |
| `/start <url> <max> [interval] [proxy]` | Mulai mengirim traffic. Contoh: `/start blogku.com 500 3000 yes` |
| `/stop` | Hentikan proses traffic yang sedang berjalan. |
| `/status` | Cek status bot apakah sedang berjalan atau idle. |
| `/proxy on/off` | Aktifkan atau nonaktifkan fitur proxy. |
| `/help` | Tampilkan bantuan perintah. |

## ⚠️ Disclaimer
Gunakan alat ini dengan bijak. Penyalahgunaan untuk melanggar ketentuan layanan platform pihak ketiga adalah tanggung jawab pengguna sepenuhnya.
