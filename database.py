import sqlite3
from datetime import datetime
import json
import os

DB_PATH = 'analysis_history.db'

def init_db():
    """Initialize database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        analysis_type TEXT NOT NULL,
        text TEXT,
        sentiment TEXT,
        bullying TEXT,
        s_prob REAL,
        b_prob REAL,
        toxic_words TEXT,
        url TEXT,
        comments_count INTEGER,
        sentiment_dist TEXT,
        bullying_dist TEXT,
        timestamp TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    conn.close()

def save_analysis(analysis_type, data, user_id=None):
    """Save analysis to database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Print debug info
        print(f"[DEBUG] Saving analysis - Type: {analysis_type}, User ID: {user_id}")
        
        if analysis_type == 'text' or analysis_type == 'pdf':
            timestamp = data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            c.execute('''INSERT INTO analyses 
                        (user_id, analysis_type, text, sentiment, bullying, s_prob, b_prob, toxic_words, timestamp)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (user_id,
                      analysis_type,
                      data.get('text', ''),
                      data.get('sentiment', ''),
                      data.get('bullying', ''),
                      data.get('s_prob', 0),
                      data.get('b_prob', 0),
                      json.dumps(data.get('toxic', [])),
                      timestamp))
            print(f"[DEBUG] Text/PDF analysis saved successfully")
        
        elif analysis_type == 'youtube':
            sentiment_dist = data.get('sentiment_dist', {})
            bullying_dist = data.get('bullying_dist', {})
            timestamp = data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            
            c.execute('''INSERT INTO analyses 
                        (user_id, analysis_type, url, comments_count, sentiment_dist, bullying_dist, timestamp)
                        VALUES (?, ?, ?, ?, ?, ?, ?)''',
                     (user_id,
                      analysis_type,
                      data.get('url', ''),
                      len(data.get('comments', [])),
                      json.dumps(sentiment_dist),
                      json.dumps(bullying_dist),
                      timestamp))
            print(f"[DEBUG] YouTube analysis saved successfully")
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] Error saving analysis: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_all_analyses(user_id=None):
    """Get analyses from database, latest first. If user_id provided, get only user's analyses"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        if user_id:
            c.execute('''SELECT id, analysis_type, text, sentiment, bullying, s_prob, b_prob, 
                               url, comments_count, timestamp, created_at
                        FROM analyses 
                        WHERE user_id = ?
                        ORDER BY created_at DESC 
                        LIMIT 100''', (user_id,))
            print(f"[DEBUG] Fetching analyses for user_id: {user_id}")
        else:
            c.execute('''SELECT id, analysis_type, text, sentiment, bullying, s_prob, b_prob, 
                               url, comments_count, timestamp, created_at
                        FROM analyses 
                        WHERE user_id IS NULL
                        ORDER BY created_at DESC 
                        LIMIT 100''')
            print(f"[DEBUG] Fetching guest analyses (user_id IS NULL)")
        
        analyses = c.fetchall()
        result = [dict(row) for row in analyses]
        print(f"[DEBUG] Found {len(result)} analyses")
        conn.close()
        return result
    except Exception as e:
        print(f"[ERROR] Error fetching analyses: {e}")
        import traceback
        traceback.print_exc()
        return []

def get_analysis_by_id(analysis_id):
    """Get a specific analysis by ID"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        c.execute('''SELECT * FROM analyses WHERE id = ?''', (analysis_id,))
        
        analysis = c.fetchone()
        conn.close()
        
        if analysis:
            data = dict(analysis)
            # Parse JSON fields
            if data.get('toxic_words'):
                data['toxic_words'] = json.loads(data['toxic_words'])
            if data.get('sentiment_dist'):
                data['sentiment_dist'] = json.loads(data['sentiment_dist'])
            if data.get('bullying_dist'):
                data['bullying_dist'] = json.loads(data['bullying_dist'])
            return data
        return None
    except Exception as e:
        print(f"Error fetching analysis: {e}")
        return None

def delete_analysis(analysis_id, user_id=None):
    """Delete an analysis by ID. If user_id provided, verify ownership first"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        if user_id:
            # Verify user owns this analysis
            c.execute('SELECT user_id FROM analyses WHERE id = ?', (analysis_id,))
            result = c.fetchone()
            if not result or result[0] != user_id:
                conn.close()
                return False  # User doesn't own this analysis
        
        c.execute('DELETE FROM analyses WHERE id = ?', (analysis_id,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error deleting analysis: {e}")
        return False

def clear_all_analyses():
    """Clear all analyses (use with caution)"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        c.execute('DELETE FROM analyses')
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error clearing analyses: {e}")
        return False

# Initialize database on module import
if not os.path.exists(DB_PATH):
    init_db()
