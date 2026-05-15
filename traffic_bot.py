#!/usr/bin/env python3

import requests
import time
import random
import threading
import os
import json
import sys
from datetime import datetime

BOT_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

running = False
stop_flag = threading.Event()
config = {
    "target_url": "",
    "max_views": 100,
    "interval_ms": 3000,
    "proxy_list": [],
    "use_proxy": False,
    "use_random_ua": True
}

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36"
]

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        if len(text) > 4000:
            chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
            for chunk in chunks:
                data = {"chat_id": CHAT_ID, "text": chunk, "parse_mode": "HTML"}
                requests.post(url, data=data, timeout=10)
        else:
            data = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}
            requests.post(url, data=data, timeout=10)
    except Exception as e:
        print(f"[ERROR] Gagal kirim Telegram: {e}")

def get_proxies():
    proxy_list = []
    if os.path.exists("proxies.txt"):
        with open("proxies.txt", "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    proxy_list.append(line)
    return proxy_list

def traffic_worker():
    global running, config
    
    success_count = 0
    fail_count = 0
    target = config["target_url"].rstrip("/")
    max_views = config["max_views"]
    interval = config["interval_ms"] / 1000.0
    use_proxy = config["use_proxy"]
    proxies = config["proxy_list"] if use_proxy else []
    proxy_idx = 0
    
    stop_flag.clear()
    
    send_telegram(
        f"🚀 <b>TRAFFIC BOT START</b>\n"
        f"├ Target: {target}\n"
        f"├ Max Views: {max_views}\n"
        f"├ Interval: {int(interval*1000)}ms\n"
        f"├ Proxy: {'ON (' + str(len(proxies)) + ' proxies)' if use_proxy else 'OFF'}\n"
        f"└ Random UA: {'ON' if config['use_random_ua'] else 'OFF'}"
    )
    
    for i in range(1, max_views + 1):
        if stop_flag.is_set():
            send_telegram(f"⏹ <b>TRAFFIC STOPPED</b> | Success: {success_count} | Failed: {fail_count}")
            running = False
            return
        
        headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
            "Referer": "https://www.google.com/",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        
        if config["use_random_ua"]:
            headers["User-Agent"] = random.choice(USER_AGENTS)
        else:
            headers["User-Agent"] = "Mozilla/5.0 (compatible; TrafficBot/1.0)"
        
        url = f"{target}?_={int(time.time()*1000)}"
        
        proxy_dict = None
        proxy_str = "None"
        if use_proxy and proxies:
            p = proxies[proxy_idx % len(proxies)]
            proxy_idx += 1
            proxy_str = p
            if p.startswith("http://") or p.startswith("https://"):
                proxy_dict = {"http": p, "https": p}
            elif p.startswith("socks5://") or p.startswith("socks4://"):
                proxy_dict = {"http": p, "https": p}
            else:
                proxy_dict = {"http": f"http://{p}", "https": f"http://{p}"}
        
        try:
            start_t = time.time()
            r = requests.get(url, headers=headers, proxies=proxy_dict, timeout=30, allow_redirects=True)
            elapsed = round((time.time() - start_t) * 1000)
            
            status = r.status_code
            size = len(r.content)
            
            if status == 200:
                success_count += 1
                msg = (
                    f"✅ <b>VIEW #{i}</b>\n"
                    f"├ Status: {status} OK\n"
                    f"├ Size: {size} bytes\n"
                    f"├ Waktu: {elapsed}ms\n"
                    f"├ Proxy: {proxy_str}\n"
                    f"└ UA: {headers['User-Agent'][:50]}..."
                )
                send_telegram(msg)
            else:
                fail_count += 1
                msg = (
                    f"⚠️ <b>VIEW #{i} (UNEXPECTED)</b>\n"
                    f"├ Status: {status}\n"
                    f"├ Size: {size} bytes\n"
                    f"├ Proxy: {proxy_str}\n"
                    f"└ UA: {headers['User-Agent'][:50]}..."
                )
                send_telegram(msg)
                
        except requests.exceptions.ConnectTimeout:
            fail_count += 1
            send_telegram(f"⏱ <b>VIEW #{i} TIMEOUT</b>\n├ Proxy: {proxy_str}\n└ Koneksi timeout >30s")
        except requests.exceptions.ProxyError:
            fail_count += 1
            send_telegram(f"🔌 <b>VIEW #{i} PROXY ERROR</b>\n├ Proxy: {proxy_str}\n└ Proxy tidak merespon")
        except Exception as e:
            fail_count += 1
            send_telegram(f"❌ <b>VIEW #{i} ERROR</b>\n├ Proxy: {proxy_str}\n└ {str(e)[:100]}")
        
        actual_delay = interval * random.uniform(0.8, 1.2)
        time.sleep(actual_delay)
    
    running = False
    durasi = max_views * interval
    send_telegram(
        f"✅ <b>TRAFFIC BOT COMPLETE!</b>\n"
        f"├ Target: {target}\n"
        f"├ Success: {success_count}\n"
        f"├ Failed: {fail_count}\n"
        f"├ Total: {max_views} views\n"
        f"└ Estimasi durasi: {durasi:.0f} detik ({durasi/60:.1f} menit)"
    )

def handle_command(text):
    global running, config
    
    cmd = text.strip().lower()
    
    if cmd.startswith("/start"):
        parts = text.strip().split()
        if len(parts) < 3:
            return "❌ <b>Format salah!</b>\n<code>/start &lt;url&gt; &lt;max_views&gt; [interval_ms] [proxy:yes/no]</code>\n\nContoh:\n<code>/start https://contoh.blogspot.com 200 3000 no</code>\n<code>/start https://contoh.blogspot.com 100 5000 yes</code>"
        
        if running:
            return "⚠️ Bot sedang berjalan! Stop dulu dengan /stop"
        
        url = parts[1]
        if not url.startswith("http"):
            url = "https://" + url
        
        try:
            max_v = int(parts[2])
        except:
            return "❌ max_views harus angka"
        
        interval_ms = 3000
        if len(parts) > 3:
            try:
                interval_ms = int(parts[3])
            except:
                pass
        
        use_proxy = False
        if len(parts) > 4:
            use_proxy = parts[4].lower() in ["yes", "y", "true", "1"]
        
        config["target_url"] = url
        config["max_views"] = max_v
        config["interval_ms"] = interval_ms
        config["use_proxy"] = use_proxy
        config["proxy_list"] = get_proxies() if use_proxy else []
        
        if use_proxy and len(config["proxy_list"]) == 0:
            return "⚠️ Proxy mode ON tapi file <code>proxies.txt</code> tidak ditemukan atau kosong!\nBuat file <code>proxies.txt</code> dan isi proxy per baris."
        
        thread = threading.Thread(target=traffic_worker, daemon=True)
        thread.start()
        running = True
        
        return f"✅ <b>STARTING...</b>\nPerintah diterima, traffic akan segera dimulai."
    
    elif cmd.startswith("/stop"):
        if not running:
            return "⚠️ Bot sedang tidak berjalan."
        stop_flag.set()
        return "⏹ <b>STOPPING...</b>\nProses akan berhenti setelah view saat ini selesai."
    
    elif cmd.startswith("/status"):
        if running:
            return f"🟢 <b>STATUS: RUNNING</b>\n├ Target: {config['target_url']}\n├ Max: {config['max_views']} views\n├ Interval: {config['interval_ms']}ms\n└ Proxy: {'ON (' + str(len(config['proxy_list'])) + ' proxies)' if config['use_proxy'] else 'OFF'}"
        else:
            return "🔴 <b>STATUS: IDLE</b>\nGunakan /start untuk memulai."
    
    elif cmd.startswith("/help"):
        return (
            "<b>🤖 TRAFFIC BOT COMMANDS</b>\n\n"
            "<b>/start &lt;url&gt; &lt;max&gt; [interval] [proxy]</b>\n"
            "Mulai traffic ke URL target\n"
            "Contoh: <code>/start blogku.blogspot.com 500 3000 no</code>\n\n"
            "<b>/stop</b>\n"
            "Hentikan traffic yang sedang berjalan\n\n"
            "<b>/status</b>\n"
            "Cek status bot (running/idle)\n\n"
            "<b>/proxy on/off</b>\n"
            "Aktifkan/nonaktifkan proxy\n\n"
            "<b>/help</b>\n"
            "Tampilkan pesan ini\n\n"
            "<b>Parameter:</b>\n"
            "• url = URL target (blogspot/blogger)\n"
            "• max = jumlah view maksimal\n"
            "• interval_ms = jeda antar request (default: 3000)\n"
            "• proxy = yes/no (default: no)"
        )
    
    elif cmd.startswith("/proxy"):
        parts = text.strip().split()
        if len(parts) < 2:
            return f"ℹ️ Proxy: {'ON' if config['use_proxy'] else 'OFF'} ({len(get_proxies())} proxies tersedia)\nGunakan: <code>/proxy on</code> atau <code>/proxy off</code>"
        if parts[1].lower() in ["on", "yes", "1", "true"]:
            proxies = get_proxies()
            if not proxies:
                return "⚠️ File <code>proxies.txt</code> tidak ditemukan atau kosong!"
            config["use_proxy"] = True
            config["proxy_list"] = proxies
            return f"✅ Proxy ENABLED ({len(proxies)} proxies loaded)"
        else:
            config["use_proxy"] = False
            config["proxy_list"] = []
            return "✅ Proxy DISABLED"
    
    return None

def get_updates(offset=0):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"offset": offset, "timeout": 30}
    try:
        r = requests.get(url, params=params, timeout=35)
        data = r.json()
        if data.get("ok"):
            return data.get("result", [])
    except:
        pass
    return []

def main():
    send_telegram(
        f"🤖 <b>TRAFFIC BOT ONLINE</b>\n"
        f"├ Waktu: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"├ Ketik /help untuk bantuan\n"
        f"└ Status: IDLE - menunggu perintah..."
    )
    
    print("[+] Traffic Bot Online - Menunggu perintah...")
    
    last_update_id = 0
    
    while True:
        try:
            updates = get_updates(last_update_id + 1)
            
            for update in updates:
                update_id = update.get("update_id", 0)
                if update_id > last_update_id:
                    last_update_id = update_id
                
                message = update.get("message", {})
                chat_id = message.get("chat", {}).get("id")
                text = message.get("text", "")
                
                if str(chat_id) != CHAT_ID and chat_id is not None:
                    continue
                
                if text.startswith("/"):
                    print(f"[+] Command: {text}")
                    response = handle_command(text)
                    if response:
                        send_telegram(response)
            
            time.sleep(0.5)
            
        except KeyboardInterrupt:
            print("\n[!] Shutdown...")
            if running:
                stop_flag.set()
            send_telegram("🔴 <b>BOT SHUTDOWN</b>")
            break
        except Exception as e:
            print(f"[ERROR] Main loop: {e}")
            time.sleep(2)

if __name__ == "__main__":
    print("""
╔══════════════════════════════╗
║     TELEGRAM TRAFFIC BOT     ║
║   Blogger Traffic Generator  ║
╚══════════════════════════════╝
    """)
    
    if BOT_TOKEN == "ISI_TOKEN_DARI_BOTFATHER":
        print("[!] ERROR: Ganti BOT_TOKEN dulu!")
        sys.exit(1)
    
    if CHAT_ID == "ISI_CHAT_ID_KAMU":
        print("[!] ERROR: Ganti CHAT_ID dulu!")
        sys.exit(1)
    
    main()
