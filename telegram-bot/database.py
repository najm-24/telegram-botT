import sqlite3
import datetime

DB_NAME = 'bot_database.db'

def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # جدول المستخدمين
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        is_active INTEGER DEFAULT 1,
        join_date TEXT
    )''')
    
    # جدول الحسابات المربوطة
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        session_name TEXT,
        phone TEXT,
        FOREIGN KEY (user_id) REFERENCES users (user_id)
    )''')
    
    # جدول المهام المجدولة - الترتيب مهم للمطابقة مع bot.py
    # t_id, u_id, _, ad_text, _, _, min_int, max_int, start_t, end_t, last_run, _ = task
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        media_path TEXT,
        ad_text TEXT,
        days INTEGER,
        is_active INTEGER DEFAULT 1,
        min_interval INTEGER,
        max_interval INTEGER,
        start_time TEXT,
        end_time TEXT,
        last_run TEXT,
        extra TEXT
    )''')
    
    conn.commit()
    conn.close()

def add_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id, join_date, is_active) VALUES (?, ?, ?)', 
                   (user_id, datetime.datetime.now().isoformat(), 1))
    cursor.execute('UPDATE users SET is_active = 1 WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def deactivate_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET is_active = 0 WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def add_account(user_id, session_name, phone):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO accounts (user_id, session_name, phone) VALUES (?, ?, ?)', 
                   (user_id, session_name, phone))
    conn.commit()
    conn.close()

def get_user_accounts(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT session_name FROM accounts WHERE user_id = ?', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [row['session_name'] for row in rows]

def delete_account(user_id, session_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM accounts WHERE user_id = ? AND session_name = ?', (user_id, session_name))
    conn.commit()
    conn.close()

def add_scheduled_task(user_id, ad_text, media_path, days, min_interval, max_interval):
    conn = get_connection()
    cursor = conn.cursor()
    start_time = datetime.datetime.now()
    end_time = start_time + datetime.timedelta(days=days)
    
    cursor.execute('''
    INSERT INTO tasks (user_id, media_path, ad_text, days, is_active, min_interval, max_interval, start_time, end_time)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, media_path, ad_text, days, 1, min_interval, max_interval, start_time.isoformat(), end_time.isoformat()))
    
    conn.commit()
    conn.close()

def has_active_tasks(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM tasks WHERE user_id = ? AND is_active = 1 LIMIT 1', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row is not None

def deactivate_all_user_tasks(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET is_active = 0 WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def get_active_tasks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE is_active = 1')
    rows = cursor.fetchall()
    conn.close()
    # تحويل الصفوف إلى ريست (tuples) ليتمكن bot.py من فك الحزمة (unpacking)
    return [tuple(row) for row in rows]

def deactivate_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET is_active = 0 WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()

def update_task_last_run(task_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET last_run = ? WHERE id = ?', (datetime.datetime.now().isoformat(), task_id))
    conn.commit()
    conn.close()
