# Free Database Options for Your Project

## Best Options for Your Use Case

### 1. **SQLite** (Recommended for Simple Use)
**Why it's perfect:**
- ✅ **100% Free** - No cost ever
- ✅ **No server needed** - File-based database
- ✅ **Zero setup** - Works out of the box
- ✅ **Perfect for tracking laptops/ports**
- ✅ **Lightweight** - Small footprint

**Use case:** Track which laptops are using which ports, store connection logs

**Setup:**
```python
import sqlite3

# Create database
conn = sqlite3.connect('tunnel_db.db')
cursor = conn.cursor()

# Create table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS laptops (
        id INTEGER PRIMARY KEY,
        laptop_name TEXT,
        vps_port INTEGER UNIQUE,
        local_port INTEGER,
        registered_at TIMESTAMP,
        last_seen TIMESTAMP
    )
''')
conn.commit()
```

**Best for:** Small to medium scale (1-1000 laptops), simple tracking

---

### 2. **PostgreSQL** (Free & Powerful)
**Why it's great:**
- ✅ **100% Free** - Open source
- ✅ **Production-ready** - Used by major companies
- ✅ **Can run on your VPS** - Same server
- ✅ **Scalable** - Handles millions of records

**Setup on VPS:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib

# Create database
sudo -u postgres createdb tunnel_db
```

**Best for:** Medium to large scale, if you need advanced queries

---

### 3. **AWS RDS Free Tier** (Cloud Database)
**Why consider it:**
- ✅ **Free for 12 months** - 750 hours/month
- ✅ **Managed service** - AWS handles everything
- ✅ **MySQL or PostgreSQL** - Your choice
- ✅ **Automatic backups**

**Limitations:**
- ⚠️ Only free for first year
- ⚠️ Limited to 20GB storage
- ⚠️ db.t2.micro instance only

**Best for:** If you're already using AWS, want managed service

---

### 4. **Supabase** (Free Tier)
**Why it's good:**
- ✅ **Free tier** - 500MB database, 2GB bandwidth
- ✅ **PostgreSQL-based** - Full SQL support
- ✅ **Built-in API** - Auto-generated REST API
- ✅ **Real-time** - WebSocket support
- ✅ **Easy setup** - Web interface

**Limitations:**
- ⚠️ 500MB storage limit on free tier
- ⚠️ Rate limits on free tier

**Best for:** If you want a cloud database with easy setup

---

### 5. **MongoDB Atlas Free Tier**
**Why consider:**
- ✅ **Free forever** - 512MB storage
- ✅ **Cloud-hosted** - No server management
- ✅ **NoSQL** - Flexible schema

**Limitations:**
- ⚠️ 512MB storage limit
- ⚠️ Shared cluster (slower)

**Best for:** If you prefer NoSQL/document storage

---

## Recommendation for Your Project

### **Option 1: SQLite** (Simplest)
**Perfect if you need:**
- Track laptop registrations
- Store port assignments
- Log connections
- Simple queries

**Pros:**
- Zero setup
- No server needed
- Works on any laptop
- Perfect for your scale (50-200 laptops)

**Cons:**
- Single file (backup = copy file)
- Not ideal for multiple servers

---

### **Option 2: PostgreSQL on VPS** (Best for Production)
**Perfect if you need:**
- Multiple servers accessing same DB
- Complex queries
- Better performance at scale
- Production-ready

**Pros:**
- Free forever
- Runs on your existing VPS
- Industry standard
- Handles 1000+ laptops easily

**Cons:**
- Requires installation on VPS
- Slightly more setup

---

## Quick Implementation Example (SQLite)

### Track Laptops and Ports

```python
import sqlite3
from datetime import datetime

class TunnelDB:
    def __init__(self, db_path='tunnel.db'):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS laptops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                laptop_name TEXT,
                vps_port INTEGER UNIQUE NOT NULL,
                local_port INTEGER,
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        self.conn.commit()
    
    def register_laptop(self, laptop_name, vps_port, local_port):
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO laptops (laptop_name, vps_port, local_port, last_seen)
                VALUES (?, ?, ?, ?)
            ''', (laptop_name, vps_port, local_port, datetime.now()))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # Port already in use
    
    def get_next_available_port(self, start_port=8080, max_port=9999):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT vps_port FROM laptops WHERE is_active = 1
        ''')
        used_ports = {row[0] for row in cursor.fetchall()}
        
        for port in range(start_port, max_port + 1):
            if port not in used_ports:
                return port
        return None
    
    def update_last_seen(self, vps_port):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE laptops SET last_seen = ? WHERE vps_port = ?
        ''', (datetime.now(), vps_port))
        self.conn.commit()
```

---

## My Recommendation

**For your use case (50-200 laptops, simple tracking):**

### **Start with SQLite** ✅
- Easiest to implement
- No setup required
- Perfect for your scale
- Can migrate to PostgreSQL later if needed

**If you need more later:**
- Move to PostgreSQL on your VPS
- Or use Supabase free tier for cloud

---

## Quick Start with SQLite

1. **No installation needed** - Python includes SQLite
2. **Just use it** - Import and create database
3. **Store in your project** - `tunnel.db` file
4. **Backup** - Just copy the `.db` file

**Example:**
```python
import sqlite3

# That's it! No installation, no server
conn = sqlite3.connect('tunnel.db')
# Start using it immediately
```

---

## Summary

| Database | Cost | Setup | Best For |
|----------|------|-------|----------|
| **SQLite** | Free | None | ✅ **Your project** |
| PostgreSQL | Free | Easy | Production scale |
| AWS RDS | Free 1yr | Medium | AWS ecosystem |
| Supabase | Free tier | Easy | Cloud database |
| MongoDB Atlas | Free tier | Easy | NoSQL needs |

**My vote: Start with SQLite, upgrade to PostgreSQL if needed!**

