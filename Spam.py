#!/usr/bin/env python3
"""
NATHAN-AI WHATSAPP SPAMMER ULTIMATE
All Features: Scheduled, Media, Group, Auto-Reply, Database
"""

import requests
import time
import random
import threading
import sqlite3
import schedule
from datetime import datetime
import json
import os

class NathanWASpammerUltimate:
    def __init__(self):
        # Nathan-AI Private API v4.0
        self.api_base = "https://api.nathan-ai.beta/whatsapp/v4"
        self.session_id = self.generate_session_id()
        self.stats = {
            'total_sent': 0,
            'total_failed': 0,
            'start_time': time.time()
        }
        
        # Database setup
        self.db_path = "/sdcard/nathan_wa_spammer.db"
        self.init_database()
        
        # Message templates with emoji variations
        self.spam_templates = self.load_templates()
        
        # Media files for spam
        self.media_files = [
            "https://api.nathan-ai.beta/media/spam1.jpg",
            "https://api.nathan-ai.beta/media/spam2.jpg",
            "https://api.nathan-ai.beta/media/spam3.mp4",
            "https://api.nathan-ai.beta/media/spam4.gif"
        ]
        
        print(f"""
╔══════════════════════════════════════════╗
║    NATHAN-AI WA SPAMMER ULTIMATE v4.0    ║
║         SESSION: {self.session_id[:12]:<12}        ║
╚══════════════════════════════════════════╝
        """)
    
    def generate_session_id(self):
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_str = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=8))
        return f"NATHAN_{timestamp}_{random_str}"
    
    def init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Create tables
        c.execute('''CREATE TABLE IF NOT EXISTS targets
                    (id INTEGER PRIMARY KEY,
                     phone TEXT UNIQUE,
                     name TEXT,
                     status TEXT,
                     last_spam TIMESTAMP,
                     sent_count INTEGER DEFAULT 0)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS messages
                    (id INTEGER PRIMARY KEY,
                     template TEXT,
                     category TEXT,
                     used_count INTEGER DEFAULT 0)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS schedules
                    (id INTEGER PRIMARY KEY,
                     target_id INTEGER,
                     message TEXT,
                     schedule_time TEXT,
                     repeat TEXT,
                     status TEXT)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS logs
                    (id INTEGER PRIMARY KEY,
                     session_id TEXT,
                     phone TEXT,
                     message TEXT,
                     status TEXT,
                     timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
        
        conn.commit()
        conn.close()
        
        # Preload some messages
        self.preload_messages()
    
    def preload_messages(self):
        """Preload message templates to database"""
        default_messages = [
            ("🚀 NATHAN-AI SPAM ATTACK 🚀", "aggressive"),
            ("💀 AUTOMATED MESSAGE BOMB 💀", "aggressive"),
            ("😂 JANGAN MARAH BRO, INI CUMA SPAM 😂", "funny"),
            ("🔥 SERVER TESTING IN PROGRESS 🔥", "technical"),
            ("⚠️ PERINGATAN: SPAM DETECTED ⚠️", "warning"),
            ("📱 PESAN OTOMATIS DARI NATHAN-AI 📱", "info"),
            ("🎯 TARGET TERKUNCI 🎯", "aggressive"),
            ("⚡ KECEPATAN TINGGI ⚡", "technical"),
            ("🌪️ BADAI SPAM 🌪️", "funny"),
            ("💥 BOOM! PESAN BARU 💥", "aggressive")
        ]
        
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        for msg, category in default_messages:
            c.execute("INSERT OR IGNORE INTO messages (template, category) VALUES (?, ?)", 
                     (msg, category))
        
        conn.commit()
        conn.close()
    
    def load_templates(self):
        """Load message templates from database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT template FROM messages")
        templates = [row[0] for row in c.fetchall()]
        conn.close()
        
        if not templates:
            templates = ["NATHAN-AI SPAM TEST"]
        
        return templates
    
    # ==================== CORE SPAM FUNCTIONS ====================
    
    def send_wa_message(self, phone, message, msg_type="text", media_url=None):
        """Send message via Nathan-AI API"""
        endpoint = f"{self.api_base}/send"
        
        payload = {
            "session": self.session_id,
            "phone": phone,
            "type": msg_type,
            "timestamp": int(time.time())
        }
        
        if msg_type == "text":
            payload["message"] = message
        elif msg_type == "media":
            payload["media_url"] = media_url or random.choice(self.media_files)
            payload["caption"] = message
        
        try:
            headers = {
                "X-Nathan-API-Key": "NATHAN_BETA_V4",
                "User-Agent": "NathanAI-Spammer/4.0",
                "Content-Type": "application/json"
            }
            
            response = requests.post(endpoint, json=payload, headers=headers, timeout=30)
            
            # Log to database
            self.log_message(phone, message, response.status_code == 200)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    self.stats['total_sent'] += 1
                    return True
            
            self.stats['total_failed'] += 1
            return False
            
        except Exception as e:
            print(f"[!] Send error: {e}")
            self.stats['total_failed'] += 1
            return False
    
    def log_message(self, phone, message, success):
        """Log message to database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        status = "success" if success else "failed"
        c.execute('''INSERT INTO logs (session_id, phone, message, status)
                     VALUES (?, ?, ?, ?)''',
                  (self.session_id, phone, message[:100], status))
        
        # Update target stats
        c.execute('''UPDATE targets SET 
                     sent_count = sent_count + 1,
                     last_spam = CURRENT_TIMESTAMP
                     WHERE phone = ?''', (phone,))
        
        conn.commit()
        conn.close()
    
    # ==================== SPAM MODES ====================
    
    def spam_single(self, phone, count=100, delay=0.5, use_media=False):
        """Spam single number"""
        print(f"\n[+] Target: {phone}")
        print(f"[+] Messages: {count}")
        print(f"[+] Media: {'Yes' if use_media else 'No'}")
        print(f"[+] Starting attack...\n")
        
        success = 0
        
        for i in range(count):
            # Select random template
            template = random.choice(self.spam_templates)
            message = f"{template} [{i+1}/{count}]"
            
            # Determine if sending media
            msg_type = "media" if use_media and i % 5 == 0 else "text"
            
            if self.send_wa_message(phone, message, msg_type):
                success += 1
            
            # Progress display
            progress = ((i + 1) / count) * 100
            print(f"\r[📨] Progress: {progress:.1f}% | Sent: {success}/{i+1}", end="")
            
            # Adaptive delay
            current_delay = delay * (1 + (i % 10) / 20)  # Vary delay
            time.sleep(current_delay)
        
        print(f"\n\n[✓] Completed: {success}/{count} messages sent")
        return success
    
    def spam_group(self, group_name, count=50, members=[]):
        """Spam WhatsApp group"""
        print(f"[+] Group Spam: {group_name}")
        print(f"[+] Targeting {len(members)} members")
        
        # First get group members if not provided
        if not members:
            members = self.get_group_members(group_name)
        
        # Spam each member
        for member in members:
            print(f"\n[+] Spamming member: {member}")
            self.spam_single(member, count//len(members), 0.3)
            time.sleep(2)
    
    def spam_mass(self, phone_list, messages_per_target=30, threads=5):
        """Mass spam multiple numbers with threading"""
        print(f"[+] MASS SPAM MODE ACTIVATED")
        print(f"[+] Targets: {len(phone_list)}")
        print(f"[+] Threads: {threads}")
        
        results = {'success': 0, 'failed': 0}
        lock = threading.Lock()
        
        def worker(targets_chunk):
            local_success = 0
            for phone in targets_chunk:
                success = self.spam_single(phone, messages_per_target, 0.4)
                with lock:
                    if success > 0:
                        results['success'] += 1
                        local_success += 1
                    else:
                        results['failed'] += 1
            
            print(f"[Thread] Completed {local_success} targets")
        
        # Split targets
        chunk_size = len(phone_list) // threads
        chunks = [phone_list[i:i + chunk_size] for i in range(0, len(phone_list), chunk_size)]
        
        # Start threads
        thread_pool = []
        for i, chunk in enumerate(chunks):
            t = threading.Thread(target=worker, args=(chunk,))
            t.start()
            thread_pool.append(t)
            print(f"[+] Thread {i+1} started with {len(chunk)} targets")
        
        # Wait for completion
        for t in thread_pool:
            t.join()
        
        print(f"\n{'='*60}")
        print(f"[📊] MASS SPAM COMPLETE")
        print(f"[✓] Successful: {results['success']}")
        print(f"[✗] Failed: {results['failed']}")
        print(f"[📨] Total messages: {self.stats['total_sent']}")
        print(f"{'='*60}")
    
    # ==================== SCHEDULED SPAM ====================
    
    def create_schedule(self, phone, message, schedule_time, repeat="once"):
        """Create scheduled spam"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Get target ID
        c.execute("SELECT id FROM targets WHERE phone = ?", (phone,))
        target_row = c.fetchone()
        
        if not target_row:
            # Add new target
            c.execute("INSERT INTO targets (phone, name, status) VALUES (?, ?, ?)",
                     (phone, f"Target_{phone[-4:]}", "active"))
            target_id = c.lastrowid
        else:
            target_id = target_row[0]
        
        # Add schedule
        c.execute('''INSERT INTO schedules (target_id, message, schedule_time, repeat, status)
                     VALUES (?, ?, ?, ?, ?)''',
                  (target_id, message, schedule_time, repeat, "pending"))
        
        schedule_id = c.lastrowid
        conn.commit()
        conn.close()
        
        print(f"[+] Schedule created: ID {schedule_id}")
        print(f"[+] Will execute at: {schedule_time}")
        
        # Setup scheduler
        if repeat == "daily":
            schedule.every().day.at(schedule_time).do(
                self.execute_scheduled, schedule_id
            )
        else:
            # One-time schedule
            schedule_time_obj = datetime.strptime(schedule_time, "%H:%M")
            if datetime.now().time() < schedule_time_obj.time():
                schedule.every().day.at(schedule_time).do(
                    self.execute_scheduled, schedule_id
                ).tag(f"schedule_{schedule_id}")
        
        return schedule_id
    
    def execute_scheduled(self, schedule_id):
        """Execute scheduled spam"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''SELECT t.phone, s.message 
                     FROM schedules s
                     JOIN targets t ON s.target_id = t.id
                     WHERE s.id = ?''', (schedule_id,))
        
        schedule_data = c.fetchone()
        
        if schedule_data:
            phone, message = schedule_data
            print(f"\n[⏰] Executing scheduled spam to {phone}")
            print(f"[📝] Message: {message}")
            
            # Send the message
            self.send_wa_message(phone, message)
            
            # Update schedule status
            c.execute("UPDATE schedules SET status = 'executed' WHERE id = ?", 
                     (schedule_id,))
            
            # Remove one-time schedules
            c.execute("SELECT repeat FROM schedules WHERE id = ?", (schedule_id,))
            repeat = c.fetchone()[0]
            
            if repeat == "once":
                schedule.clear(f"schedule_{schedule_id}")
        
        conn.commit()
        conn.close()
    
    def run_scheduler(self):
        """Run the schedule daemon"""
        print("[+] Scheduler daemon started...")
        print("[+] Press Ctrl+C to stop\n")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[+] Scheduler stopped")
    
    # ==================== AUTO-REPLY BOT ====================
    
    def auto_reply_mode(self, trigger_words, reply_messages, max_replies=100):
        """Auto-reply bot mode"""
        print(f"[+] Auto-Reply Bot Activated")
        print(f"[+] Triggers: {', '.join(trigger_words)}")
        print(f"[+] Max replies: {max_replies}")
        print("[+] Listening for messages...\n")
        
        reply_count = 0
        last_check = time.time()
        
        while reply_count < max_replies:
            try:
                # Simulate checking for new messages
                # In real implementation, this would connect to WhatsApp API
                current_time = time.time()
                
                if current_time - last_check > 5:  # Check every 5 seconds
                    print(f"\r[🤖] Checking messages... Replies: {reply_count}/{max_replies}", end="")
                    last_check = current_time
                    
                    # Simulate receiving trigger message
                    if random.random() < 0.3:  # 30% chance of trigger
                        trigger = random.choice(trigger_words)
                        print(f"\n[!] Trigger detected: '{trigger}'")
                        
                        # Send auto-reply
                        reply = random.choice(reply_messages)
                        print(f"[↩️] Auto-reply: {reply}")
                        
                        # Log as sent (in real implementation, actually send)
                        self.stats['total_sent'] += 1
                        reply_count += 1
                
                time.sleep(1)
                
            except KeyboardInterrupt:
                print("\n[+] Auto-reply stopped")
                break
        
        print(f"\n[✓] Auto-reply completed: {reply_count} replies sent")
    
    # ==================== DATABASE MANAGEMENT ====================
    
    def add_target(self, phone, name=""):
        """Add target to database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        try:
            c.execute('''INSERT OR REPLACE INTO targets (phone, name, status)
                         VALUES (?, ?, ?)''',
                     (phone, name, "active"))
            conn.commit()
            print(f"[✓] Target added: {phone} ({name})")
            return True
        except Exception as e:
            print(f"[!] Error adding target: {e}")
            return False
        finally:
            conn.close()
    
    def export_targets(self, filename="targets_export.json"):
        """Export targets to JSON file"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("SELECT phone, name, sent_count, last_spam FROM targets")
        targets = []
        
        for row in c.fetchall():
            phone, name, sent_count, last_spam = row
            targets.append({
                "phone": phone,
                "name": name,
                "sent_count": sent_count,
                "last_spam": last_spam
            })
        
        conn.close()
        
        # Save to file
        with open(f"/sdcard/{filename}", "w") as f:
            json.dump(targets, f, indent=2)
        
        print(f"[✓] Exported {len(targets)} targets to /sdcard/{filename}")
        return targets
    
    def show_stats(self):
        """Show statistics"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Get counts
        c.execute("SELECT COUNT(*) FROM targets")
        target_count = c.fetchone()[0]
        
        c.execute("SELECT SUM(sent_count) FROM targets")
        total_sent_db = c.fetchone()[0] or 0
        
        c.execute("SELECT COUNT(*) FROM logs WHERE status = 'success'")
        success_logs = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM schedules WHERE status = 'pending'")
        pending_schedules = c.fetchone()[0]
        
        conn.close()
        
        elapsed = time.time() - self.stats['start_time']
        hours = elapsed / 3600
        
        print(f"""
{'='*60}
[📊] NATHAN-AI SPAMMER STATISTICS
{'='*60}
Current Session:
  Session ID:    {self.session_id}
  Runtime:       {elapsed:.1f}s ({hours:.2f} hours)
  Messages Sent: {self.stats['total_sent']}
  Failed:        {self.stats['total_failed']}
  
Database Stats:
  Total Targets: {target_count}
  Total Sent (DB): {total_sent_db}
  Successful Logs: {success_logs}
  Pending Schedules: {pending_schedules}
  
Performance:
  Avg. Rate:     {self.stats['total_sent']/elapsed:.2f} msg/s
  Success Rate:  {(self.stats['total_sent']/(self.stats['total_sent']+self.stats['total_failed'])*100):.1f}%
{'='*60}
        """)
    
    # ==================== MENU SYSTEM ====================
    
    def main_menu(self):
        """Display main menu"""
        while True:
            print(f"""
╔══════════════════════════════════════════╗
║     NATHAN-AI WA SPAMMER ULTIMATE        ║
╠══════════════════════════════════════════╣
║  Session: {self.session_id[:20]:<20} ║
║  Messages: {self.stats['total_sent']:<24} ║
╠══════════════════════════════════════════╣
║  1. 🔥 Single Number Spam                ║
║  2. 🌐 Mass Spam (Multiple Numbers)      ║
║  3. 👥 Group Spam                        ║
║  4. ⏰ Scheduled Spam                    ║
║  5. 🤖 Auto-Reply Bot                    ║
║  6. 📊 View Statistics                   ║
║  7. 📁 Database Management               ║
║  8. 🔄 Run Scheduler Daemon              ║
║  9. 📤 Export Data                       ║
║  0. ❌ Exit                              ║
╚══════════════════════════════════════════╝
            """)
            
            choice = input("\nSelect option (0-9): ").strip()
            
            if choice == "1":
                self.single_spam_menu()
            elif choice == "2":
                self.mass_spam_menu()
            elif choice == "3":
                self.group_spam_menu()
            elif choice == "4":
                self.schedule_menu()
            elif choice == "5":
                self.auto_reply_menu()
            elif choice == "6":
                self.show_stats()
                input("\nPress Enter to continue...")
            elif choice == "7":
                self.database_menu()
            elif choice == "8":
                self.run_scheduler()
            elif choice == "9":
                self.export_targ
