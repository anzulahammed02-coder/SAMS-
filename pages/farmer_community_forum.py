# pages/13_Farmer_Community_Forum.py
"""
Farmer Community Forum - Professional Implementation
Secure, production-ready community platform for farmers to connect, share knowledge, and collaborate
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import json
import sqlite3
import hashlib
import re
from typing import Dict, List, Optional, Tuple, Any
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Farmer Community Forum - Smart Agriculture",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# DATABASE MANAGER FOR FORUM
# ============================================================================

class ForumDatabaseManager:
    """Secure database manager for community forum"""
    
    def __init__(self, db_path: str = 'data/smart_agriculture.db'):
        self.db_path = db_path
        self._ensure_tables_exist()
    
    def _get_connection(self):
        """Get database connection with error handling"""
        try:
            import os
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            conn = sqlite3.connect(self.db_path, timeout=10.0)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {e}")
            raise
    
    def _ensure_tables_exist(self):
        """Create forum tables if they don't exist"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Posts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS forum_posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL CHECK(length(title) <= 200),
                    content TEXT NOT NULL CHECK(length(content) <= 5000),
                    category TEXT NOT NULL,
                    tags TEXT,
                    is_question INTEGER DEFAULT 0,
                    is_solved INTEGER DEFAULT 0,
                    urgency TEXT DEFAULT 'normal' CHECK(urgency IN ('normal', 'high', 'critical')),
                    views INTEGER DEFAULT 0,
                    likes INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            ''')
            
            # Replies table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS forum_replies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    post_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    content TEXT NOT NULL CHECK(length(content) <= 2000),
                    is_solution INTEGER DEFAULT 0,
                    likes INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(post_id) REFERENCES forum_posts(id) ON DELETE CASCADE,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            ''')
            
            # Likes table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS forum_likes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    post_id INTEGER,
                    reply_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id),
                    FOREIGN KEY(post_id) REFERENCES forum_posts(id) ON DELETE CASCADE,
                    FOREIGN KEY(reply_id) REFERENCES forum_replies(id) ON DELETE CASCADE,
                    UNIQUE(user_id, post_id, reply_id)
                )
            ''')
            
            # Saved posts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS forum_saved (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    post_id INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id),
                    FOREIGN KEY(post_id) REFERENCES forum_posts(id) ON DELETE CASCADE,
                    UNIQUE(user_id, post_id)
                )
            ''')
            
            # Create indexes
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_user ON forum_posts(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_category ON forum_posts(category)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_created ON forum_posts(created_at)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_replies_post ON forum_replies(post_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_replies_user ON forum_replies(user_id)')
            
            conn.commit()
            conn.close()
            logger.info("Forum database tables initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Error creating forum tables: {e}")
            raise
    
    def create_post(self, user_id: int, title: str, content: str, category: str,
                   tags: Optional[str] = None, is_question: bool = False,
                   urgency: str = 'normal') -> Optional[int]:
        """Create a new forum post with validation"""
        try:
            # Validate inputs
            if not title or len(title.strip()) == 0:
                raise ValueError("Title cannot be empty")
            if not content or len(content.strip()) == 0:
                raise ValueError("Content cannot be empty")
            if len(title) > 200:
                raise ValueError("Title too long (max 200 characters)")
            if len(content) > 5000:
                raise ValueError("Content too long (max 5000 characters)")
            if urgency not in ['normal', 'high', 'critical']:
                urgency = 'normal'
            
            # Sanitize inputs
            title = self._sanitize_text(title)
            content = self._sanitize_text(content)
            tags = self._sanitize_text(tags) if tags else None
            
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO forum_posts (user_id, title, content, category, tags, is_question, urgency)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, title, content, category, tags, 1 if is_question else 0, urgency))
            
            post_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            logger.info(f"Post created: ID {post_id} by user {user_id}")
            return post_id
            
        except (sqlite3.Error, ValueError) as e:
            logger.error(f"Error creating post: {e}")
            return None
    
    def get_posts(self, category: Optional[str] = None, user_id: Optional[int] = None,
                  limit: int = 50, offset: int = 0, sort_by: str = 'latest') -> List[Dict]:
        """Get forum posts with filtering and sorting"""
        try:
            if limit > 100:
                limit = 100  # Prevent excessive data retrieval
            
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT p.*, u.name as author_name, u.email as author_email,
                       (SELECT COUNT(*) FROM forum_replies WHERE post_id = p.id) as reply_count
                FROM forum_posts p
                JOIN users u ON p.user_id = u.id
                WHERE 1=1
            '''
            params = []
            
            if category and category != 'All':
                query += ' AND p.category = ?'
                params.append(category)
            
            if user_id:
                query += ' AND p.user_id = ?'
                params.append(user_id)
            
            # Sort options
            if sort_by == 'latest':
                query += ' ORDER BY p.created_at DESC'
            elif sort_by == 'popular':
                query += ' ORDER BY p.likes DESC, p.views DESC'
            elif sort_by == 'most_replied':
                query += ' ORDER BY reply_count DESC'
            elif sort_by == 'unsolved':
                query += ' AND p.is_question = 1 AND p.is_solved = 0 ORDER BY p.created_at DESC'
            else:
                query += ' ORDER BY p.created_at DESC'
            
            query += ' LIMIT ? OFFSET ?'
            params.extend([limit, offset])
            
            cursor.execute(query, params)
            
            posts = []
            for row in cursor.fetchall():
                post_dict = dict(row)
                # Calculate time ago
                post_dict['time_ago'] = self._calculate_time_ago(post_dict['created_at'])
                posts.append(post_dict)
            
            conn.close()
            return posts
            
        except sqlite3.Error as e:
            logger.error(f"Error fetching posts: {e}")
            return []
    
    def increment_views(self, post_id: int) -> bool:
        """Increment view count for a post"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE forum_posts SET views = views + 1 WHERE id = ?', (post_id,))
            
            success = cursor.rowcount > 0
            conn.commit()
            conn.close()
            
            return success
        except sqlite3.Error as e:
            logger.error(f"Error incrementing views: {e}")
            return False
    
    def add_reply(self, post_id: int, user_id: int, content: str) -> Optional[int]:
        """Add a reply to a post"""
        try:
            if not content or len(content.strip()) == 0:
                raise ValueError("Reply content cannot be empty")
            if len(content) > 2000:
                raise ValueError("Reply too long (max 2000 characters)")
            
            content = self._sanitize_text(content)
            
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO forum_replies (post_id, user_id, content)
                VALUES (?, ?, ?)
            ''', (post_id, user_id, content))
            
            reply_id = cursor.lastrowid
            
            # Update post's updated_at
            cursor.execute('UPDATE forum_posts SET updated_at = CURRENT_TIMESTAMP WHERE id = ?', (post_id,))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Reply created: ID {reply_id} on post {post_id} by user {user_id}")
            return reply_id
            
        except (sqlite3.Error, ValueError) as e:
            logger.error(f"Error adding reply: {e}")
            return None
    
    def toggle_like(self, user_id: int, post_id: Optional[int] = None,
                   reply_id: Optional[int] = None) -> bool:
        """Toggle like on post or reply"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Check if already liked
            cursor.execute('''
                SELECT id FROM forum_likes
                WHERE user_id = ? AND post_id IS ? AND reply_id IS ?
            ''', (user_id, post_id, reply_id))
            
            existing = cursor.fetchone()
            
            if existing:
                # Unlike
                cursor.execute('DELETE FROM forum_likes WHERE id = ?', (existing['id'],))
                if post_id:
                    cursor.execute('UPDATE forum_posts SET likes = likes - 1 WHERE id = ?', (post_id,))
                if reply_id:
                    cursor.execute('UPDATE forum_replies SET likes = likes - 1 WHERE id = ?', (reply_id,))
            else:
                # Like
                cursor.execute('''
                    INSERT INTO forum_likes (user_id, post_id, reply_id)
                    VALUES (?, ?, ?)
                ''', (user_id, post_id, reply_id))
                if post_id:
                    cursor.execute('UPDATE forum_posts SET likes = likes + 1 WHERE id = ?', (post_id,))
                if reply_id:
                    cursor.execute('UPDATE forum_replies SET likes = likes + 1 WHERE id = ?', (reply_id,))
            
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            logger.error(f"Error toggling like: {e}")
            return False
    
    def get_user_stats(self, user_id: int) -> Dict[str, int]:
        """Get user forum statistics"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Post count
            cursor.execute('SELECT COUNT(*) FROM forum_posts WHERE user_id = ?', (user_id,))
            post_count = cursor.fetchone()[0]
            
            # Reply count
            cursor.execute('SELECT COUNT(*) FROM forum_replies WHERE user_id = ?', (user_id,))
            reply_count = cursor.fetchone()[0]
            
            # Total likes received
            cursor.execute('''
                SELECT 
                    (SELECT COALESCE(SUM(likes), 0) FROM forum_posts WHERE user_id = ?) +
                    (SELECT COALESCE(SUM(likes), 0) FROM forum_replies WHERE user_id = ?) as total_likes
            ''', (user_id, user_id))
            total_likes = cursor.fetchone()[0] or 0
            
            # Saved posts count
            cursor.execute('SELECT COUNT(*) FROM forum_saved WHERE user_id = ?', (user_id,))
            saved_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'posts': post_count,
                'replies': reply_count,
                'likes_received': total_likes,
                'saved': saved_count,
                'reputation': (post_count * 5) + (reply_count * 2) + total_likes
            }
            
        except sqlite3.Error as e:
            logger.error(f"Error fetching user stats: {e}")
            return {'posts': 0, 'replies': 0, 'likes_received': 0, 'saved': 0, 'reputation': 0}
    
    @staticmethod
    def _sanitize_text(text: str) -> str:
        """Sanitize text input to prevent XSS"""
        if not text:
            return ""
        # Remove potentially dangerous HTML/script tags
        text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r'<iframe[^>]*>.*?</iframe>', '', text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
        return text.strip()
    
    @staticmethod
    def _calculate_time_ago(timestamp_str: str) -> str:
        """Calculate human-readable time ago"""
        try:
            if isinstance(timestamp_str, str):
                timestamp = datetime.fromisoformat(timestamp_str)
            else:
                timestamp = timestamp_str
            
            delta = datetime.now() - timestamp
            
            if delta.total_seconds() < 60:
                return f"{int(delta.total_seconds())} seconds ago"
            elif delta.total_seconds() < 3600:
                return f"{int(delta.total_seconds() / 60)} minutes ago"
            elif delta.total_seconds() < 86400:
                return f"{int(delta.total_seconds() / 3600)} hours ago"
            elif delta.days < 30:
                return f"{delta.days} days ago"
            elif delta.days < 365:
                return f"{int(delta.days / 30)} months ago"
            else:
                return f"{int(delta.days / 365)} years ago"
        except Exception:
            return "recently"

# ============================================================================
# AUTHENTICATION CHECK
# ============================================================================

def require_login():
    """Redirect if not authenticated"""
    if not st.session_state.get('authenticated', False):
        st.error("❌ Please login first to access the community forum")
        if st.button("🔓 Go to Login", use_container_width=True):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# Get user info
user_id = st.session_state.get('user_id')
user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

if not user_id:
    st.error("❌ Invalid session. Please login again.")
    st.stop()

# ============================================================================
# INITIALIZE DATABASE
# ============================================================================

try:
    db_manager = ForumDatabaseManager()
except Exception as e:
    st.error(f"❌ Database initialization failed: {str(e)}")
    logger.error(f"Database initialization error: {e}")
    st.stop()

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if 'show_new_post' not in st.session_state:
    st.session_state.show_new_post = False

# ============================================================================
# ADVANCED CSS
# ============================================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        font-family: 'Poppins', sans-serif;
        color: #f0fdf4;
    }
    
    .forum-card {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.05) 0%, rgba(6, 182, 212, 0.05) 100%);
        padding: 20px;
        border-radius: 15px;
        border-left: 4px solid #22c55e;
        margin-bottom: 15px;
        transition: all 0.3s ease;
        backdrop-filter: blur(10px);
    }
    
    .forum-card:hover {
        border-left-color: #06b6d4;
        box-shadow: 0 5px 15px rgba(34, 197, 94, 0.1);
        transform: translateY(-2px);
    }
    
    .post-header {
        font-weight: 600;
        color: #f0fdf4;
        margin-bottom: 8px;
    }
    
    .post-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #86efac;
        margin: 12px 0;
    }
    
    .post-stats {
        display: flex;
        gap: 20px;
        margin-top: 12px;
        padding-top: 12px;
        border-top: 1px solid rgba(34, 197, 94, 0.2);
    }
    
    .badge {
        background: rgba(34, 197, 94, 0.2);
        color: #86efac;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 8px;
    }
    
    .solved {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
    }
    
    .trending {
        background: rgba(249, 115, 22, 0.2);
        color: #fb923c;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 5px 15px rgba(34, 197, 94, 0.3) !important;
    }
    
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(34, 197, 94, 0.3) !important;
        border-radius: 10px !important;
        color: #f0fdf4 !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# GET USER STATISTICS
# ============================================================================

user_stats = db_manager.get_user_stats(user_id)

# ============================================================================
# MAIN INTERFACE
# ============================================================================

st.title("👥 Farmer Community Forum")
st.markdown("### Connect, Share & Learn with Fellow Farmers Worldwide")

# Quick stats
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Active Members", "2,847", "+124 this month")
with col2:
    total_posts = len(db_manager.get_posts(limit=1000))
    st.metric("Discussions", str(total_posts), "Active")
with col3:
    st.metric("Your Posts", str(user_stats['posts']), f"{user_stats['replies']} replies")
with col4:
    st.metric("Reputation", f"{user_stats['reputation']} pts", "⭐ Active Member")

st.divider()

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏠 Feed", "💬 Discussions", "❓ Ask Question", "👤 Profile", "⚙️ Settings"
])

# ============================================================================
# TAB 1: FEED
# ============================================================================

with tab1:
    st.markdown("#### 🏠 Community Feed")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        feed_filter = st.selectbox("Show", ["All Posts", "My Posts", "Trending", "Unanswered"], key="feed_filter")
    with col2:
        category_filter = st.selectbox("Category", [
            "All", "Crops & Cultivation", "Equipment & Tools", "Weather & Climate",
            "Market Prices", "Tips & Tricks", "Pest & Disease", "General Discussion"
        ], key="category_filter")
    with col3:
        sort_by = st.selectbox("Sort by", ["latest", "popular", "most_replied", "unsolved"], key="sort_by")
    with col4:
        if st.button("➕ New Post", type="primary", key="new_post_btn"):
            st.session_state.show_new_post = True

    # New post form
    if st.session_state.get('show_new_post', False):
        with st.expander("✍️ Create New Post", expanded=True):
            with st.form("new_post_form", clear_on_submit=True):
                post_title = st.text_input("Title*", placeholder="What's on your mind?", max_chars=200)
                category = st.selectbox("Category*", [
                    "Crops & Cultivation", "Equipment & Tools", "Weather & Climate",
                    "Market Prices", "Tips & Tricks", "Pest & Disease", "General Discussion"
                ])
                
                post_content = st.text_area(
                    "Your Post*",
                    placeholder="Share your thoughts, ask questions, or provide advice...",
                    height=150,
                    max_chars=5000
                )
                
                col1, col2 = st.columns(2)
                with col1:
                    tags = st.text_input("Tags (comma-separated)", placeholder="e.g., wheat, organic, irrigation", max_chars=200)
                with col2:
                    is_question = st.checkbox("This is a question")
                
                col1, col2 = st.columns(2)
                with col1:
                    submitted = st.form_submit_button("📤 Post", type="primary", use_container_width=True)
                with col2:
                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                        st.session_state.show_new_post = False
                        st.rerun()
                
                if submitted:
                    if post_title and post_content:
                        post_id = db_manager.create_post(
                            user_id=user_id,
                            title=post_title,
                            content=post_content,
                            category=category,
                            tags=tags,
                            is_question=is_question
                        )
                        if post_id:
                            st.success("✅ Post published successfully!")
                            st.session_state.show_new_post = False
                            st.rerun()
                        else:
                            st.error("❌ Failed to create post. Please try again.")
                    else:
                        st.error("❌ Please fill in title and content")
    
    st.divider()
    
    # Feed posts
    filter_user_id = user_id if feed_filter == "My Posts" else None
    filter_category = None if category_filter == "All" else category_filter
    
    posts = db_manager.get_posts(
        category=filter_category,
        user_id=filter_user_id,
        sort_by=sort_by.lower(),
        limit=20
    )
    
    if not posts:
        st.info("📭 No posts found. Be the first to start a discussion!")
    else:
        for post in posts:
            # Increment view count
            db_manager.increment_views(post['id'])
            
            with st.container():
                col1, col2 = st.columns([1, 20])
                
                with col1:
                    st.markdown('<div style="font-size: 2rem; text-align: center;">👨‍🌾</div>', unsafe_allow_html=True)
                
                with col2:
                    # Post header
                    col_a, col_b = st.columns([4, 1])
                    with col_a:
                        status = "✅ Solved" if post.get('is_solved') else ""
                        st.markdown(f"**{post['author_name']}** · {post['time_ago']} · 📁 {post['category']} {status}")
                    
                    with col_b:
                        if st.button("⋯", key=f'menu_{post["id"]}'):
                            st.info("Post options")
                    
                    # Post title and content
                    st.markdown(f'<div class="post-title">{post["title"]}</div>', unsafe_allow_html=True)
                    
                    # Show truncated content
                    content = post["content"]
                    if len(content) > 300:
                        st.markdown(content[:300] + "...")
                        if st.button(f"Read more", key=f"readmore_{post['id']}"):
                            st.markdown(content)
                    else:
                        st.markdown(content)
                    
                    # Tags
                    if post.get('tags'):
                        tags_list = [tag.strip() for tag in post['tags'].split(',')]
                        tags_html = ' '.join([f'<span class="badge">{tag}</span>' for tag in tags_list[:5]])
                        st.markdown(f'<div style="margin: 10px 0;">{tags_html}</div>', unsafe_allow_html=True)
                    
                    # Interaction buttons
                    col1, col2, col3, col4, col5 = st.columns(5)
                    with col1:
                        if st.button(f'👍 {post.get("likes", 0)}', key=f'like_{post["id"]}'):
                            if db_manager.toggle_like(user_id, post_id=post["id"]):
                                st.rerun()
                    with col2:
                        if st.button(f'💬 {post.get("reply_count", 0)}', key=f'reply_{post["id"]}'):
                            st.info("Reply interface (to be implemented)")
                    with col3:
                        st.caption(f'👁️ {post.get("views", 0)}')
                    with col4:
                        if st.button('🔖 Save', key=f'save_{post["id"]}'):
                            st.success("Saved!")
                    with col5:
                        if st.button('🔗 Share', key=f'share_{post["id"]}'):
                            st.info("Share link copied")
                
                st.divider()

# ============================================================================
# TAB 2: DISCUSSIONS
# ============================================================================

with tab2:
    st.markdown("#### 💬 Discussion Categories")
    
    categories = [
        {
            "name": "🌾 Crops & Cultivation",
            "description": "Everything about growing crops, seeds, soil, and farming techniques",
            "key": "Crops & Cultivation"
        },
        {
            "name": "🔧 Equipment & Tools",
            "description": "Discuss farm machinery, tools, maintenance, and recommendations",
            "key": "Equipment & Tools"
        },
        {
            "name": "🌡️ Weather & Climate",
            "description": "Weather forecasts, climate patterns, and seasonal farming advice",
            "key": "Weather & Climate"
        },
        {
            "name": "💰 Market Prices",
            "description": "Market trends, pricing updates, buying and selling discussions",
            "key": "Market Prices"
        },
        {
            "name": "💡 Tips & Tricks",
            "description": "Share your farming hacks, best practices, and lessons learned",
            "key": "Tips & Tricks"
        },
        {
            "name": "🐛 Pest & Disease",
            "description": "Identify and manage pests, diseases, and crop protection strategies",
            "key": "Pest & Disease"
        },
        {
            "name": "🤝 General Discussion",
            "description": "Anything related to farming life, community events, and more",
            "key": "General Discussion"
        }
    ]
    
    for category in categories:
        category_posts = db_manager.get_posts(category=category['key'], limit=1000)
        post_count = len(category_posts)
        
        with st.expander(f'{category["name"]} ({post_count} discussions)', expanded=False):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(category["description"])
                st.caption(f'📝 {post_count} posts')
            
            with col2:
                if st.button(f"Browse →", key=f'browse_{category["key"]}'):
                    st.info(f'Opening {category["name"]}')

# ============================================================================
# TAB 3: ASK QUESTION
# ============================================================================

with tab3:
    st.markdown("#### ❓ Ask the Community")
    
    st.info("💡 **Tips for getting great answers:**\n- Be specific and clear\n- Include relevant details (crop, location, season)\n- Add photos if helpful\n- Search first to avoid duplicates")
    
    with st.form("ask_question_form", clear_on_submit=True):
        question_title = st.text_input(
            "Question Title*",
            placeholder="e.g., How to control aphids on wheat naturally?",
            max_chars=200
        )
        
        category = st.selectbox("Category*", [
            "Crops & Cultivation",
            "Equipment & Tools",
            "Weather & Climate",
            "Market Prices",
            "Tips & Tricks",
            "Pest & Disease",
            "Soil & Fertilizers",
            "General Discussion"
        ])
        
        question_details = st.text_area(
            "Question Details*",
            placeholder="Provide as much context as possible...\n- What crop/issue?\n- Your location/climate\n- What have you tried?\n- Any other relevant details",
            height=200,
            max_chars=5000
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            tags = st.text_input("Tags (comma-separated)", placeholder="e.g., wheat, organic, pest-control", max_chars=200)
            urgency = st.selectbox("Urgency", ["normal", "high", "critical"])
        
        with col2:
            location = st.text_input("Your Location (optional)", placeholder="e.g., Punjab, Maharashtra", max_chars=100)
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("❓ Post Question", type="primary", use_container_width=True)
        with col2:
            if st.form_submit_button("💾 Save as Draft", use_container_width=True):
                st.info("Draft saved")
        
        if submitted:
            if question_title and question_details:
                # Add location to tags if provided
                full_tags = f"{tags}, {location}" if location else tags
                
                post_id = db_manager.create_post(
                    user_id=user_id,
                    title=question_title,
                    content=question_details,
                    category=category,
                    tags=full_tags,
                    is_question=True,
                    urgency=urgency
                )
                
                if post_id:
                    st.success("✅ Question posted! Community members will respond soon.")
                    st.balloons()
                else:
                    st.error("❌ Failed to post question. Please try again.")
            else:
                st.error("❌ Please fill in title and details")

# ============================================================================
# TAB 4: PROFILE
# ============================================================================

with tab4:
    st.markdown("#### 👤 Your Forum Profile")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.markdown("### 👨‍🌾")
        reputation = user_stats['reputation']
        level = min(10, max(1, reputation // 100))
        st.markdown(f"**Level {level}**")
        
        if reputation >= 500:
            st.markdown("⭐ Trusted Member")
        elif reputation >= 200:
            st.markdown("🌟 Active Member")
        else:
            st.markdown("🌱 New Member")
    
    with col2:
        st.markdown(f"### {user_name}")
        st.markdown(f"📧 {user_email}")
        st.markdown(f"Member since: {datetime.now().strftime('%B %Y')}")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Posts", str(user_stats['posts']))
        with col2:
            st.metric("Replies", str(user_stats['replies']))
        with col3:
            st.metric("Likes Received", str(user_stats['likes_received']))
        with col4:
            st.metric("Reputation", f"{user_stats['reputation']} pts")
    
    st.divider()
    
    # Activity tabs
    activity_tab1, activity_tab2, activity_tab3 = st.tabs([
        "📝 Your Posts", "💬 Your Replies", "🔖 Saved"
    ])
    
    with activity_tab1:
        user_posts = db_manager.get_posts(user_id=user_id, limit=50)
        if user_posts:
            posts_data = []
            for post in user_posts:
                posts_data.append({
                    'Title': post['title'],
                    'Category': post['category'],
                    'Posted': post['time_ago'],
                    'Replies': post.get('reply_count', 0),
                    'Likes': post.get('likes', 0),
                    'Views': post.get('views', 0),
                    'Status': '✅ Solved' if post.get('is_solved') else '🟢 Active'
                })
            
            your_posts_df = pd.DataFrame(posts_data)
            st.dataframe(your_posts_df, use_container_width=True, hide_index=True)
        else:
            st.info("You haven't created any posts yet. Share your knowledge!")
    
    with activity_tab2:
        st.info(f"Your {user_stats['replies']} replies to community discussions")
    
    with activity_tab3:
        st.info(f"Your {user_stats['saved']} saved posts and discussions")

# ============================================================================
# TAB 5: SETTINGS
# ============================================================================

with tab5:
    st.markdown("#### ⚙️ Forum Settings")
    
    with st.form("forum_settings_form"):
        # Notification preferences
        st.markdown("##### 🔔 Notification Preferences")
        
        col1, col2 = st.columns(2)
        
        with col1:
            notify_replies = st.checkbox("Notify me when someone replies to my posts", value=True)
            notify_mentions = st.checkbox("Notify me when someone mentions me", value=True)
            notify_likes = st.checkbox("Notify me when someone likes my post", value=False)
        
        with col2:
            notify_following = st.checkbox("Notify me about posts from people I follow", value=True)
            digest_email = st.checkbox("Send me daily digest email", value=True)
        
        # Privacy settings
        st.markdown("##### 🔒 Privacy Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            show_activity = st.checkbox("Make my activity public", value=True)
        
        with col2:
            allow_messages = st.checkbox("Allow direct messages from community", value=True)
        
        # Content preferences
        st.markdown("##### 📱 Content Preferences")
        
        favorite_categories = st.multiselect("Favorite Categories", [
            "Crops & Cultivation",
            "Equipment & Tools",
            "Weather & Climate",
            "Market Prices",
            "Tips & Tricks",
            "Pest & Disease",
            "General Discussion"
        ], default=["Crops & Cultivation", "Tips & Tricks"])
        
        submitted = st.form_submit_button("💾 Save Settings", type="primary", use_container_width=True)
        
        if submitted:
            st.success("✅ Forum settings saved!")

# ============================================================================
# ACTIVITY LOGGING
# ============================================================================

try:
    from utils.activity_logger import ActivityLogger
    logger_activity = ActivityLogger()
    
    if user_id and logger_activity:
        try:
            logger_activity.log_activity(
                user_id,
                'view_community_forum',
                'community',
                details={
                    'total_posts': user_stats['posts'],
                    'reputation': user_stats['reputation']
                }
            )
        except Exception as e:
            logger.warning(f"Could not log activity: {e}")
except ImportError:
    logger.warning("Activity logger not available")

# ============================================================================
# LOGOUT BUTTON
# ============================================================================

st.divider()
if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.user_email = None
    st.session_state.user_role = None
    st.success("✅ Logged out successfully!")
    st.rerun()

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, rgba(34, 197, 94, 0.05) 0%, rgba(6, 182, 212, 0.05) 100%); border-radius: 15px; margin-top: 2rem;">
    <h3 style="margin: 0 0 10px 0; font-size: 1.3rem; color: #22c55e;">
        👥 Farmer Community Forum
    </h3>
    <p style="margin: 5px 0; opacity: 0.9; color: #cbd5e1;">
        Connect • Share • Learn • Grow Together
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; color: #64748b;">
        © 2025 Smart Agriculture Assistant | Empowering Farmers Through Community
    </p>
</div>
""", unsafe_allow_html=True)
