"""
VidIQ Clone - Refactored Main Application
Versi optimized dengan modular architecture
"""

import streamlit as st
import asyncio
from datetime import datetime

# Import configurations
from config.settings import settings
from config.constants import (
    POWER_WORDS, VIRAL_EMOJIS, VIDEO_CATEGORIES,
    ERROR_MESSAGES, SUCCESS_MESSAGES
)

# Import utilities
from utils.validators import InputValidator
from utils.security import security_manager, rate_limiter
from utils.cache_manager import cache
from utils.api_client import YouTubeAPIClient

# ===================================
# PAGE CONFIGURATION
# ===================================

st.set_page_config(
    page_title="YouTube VidIQ Clone - Optimized",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===================================
# CUSTOM STYLING
# ===================================

st.markdown("""
<style>
    .main {background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 1rem;}
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ===================================
# SESSION STATE INITIALIZATION
# ===================================

def init_session_state():
    """Initialize session state variables"""
    if 'session_id' not in st.session_state:
        st.session_state.session_id = security_manager.generate_token(16)
    
    if 'api_key_encrypted' not in st.session_state:
        st.session_state.api_key_encrypted = None
    
    if 'power_words' not in st.session_state:
        st.session_state.power_words = POWER_WORDS

init_session_state()

# ===================================
# HELPER FUNCTIONS
# ===================================

def get_api_key() -> str:
    """
    Get decrypted API key dari session state
    Returns empty string jika tidak ada
    """
    if st.session_state.api_key_encrypted:
        try:
            return security_manager.decrypt_api_key(
                st.session_state.api_key_encrypted
            )
        except:
            return ""
    return ""


def store_api_key(api_key: str):
    """
    Encrypt dan store API key di session state
    """
    try:
        encrypted = security_manager.encrypt_api_key(api_key)
        st.session_state.api_key_encrypted = encrypted
    except Exception as e:
        st.error(f"Failed to store API key: {str(e)}")


def check_rate_limit() -> bool:
    """
    Check rate limit untuk current session
    Returns True jika allowed, False jika exceeded
    """
    if not settings.ENABLE_RATE_LIMITING:
        return True
    
    session_id = st.session_state.session_id
    allowed, error = rate_limiter.check_limit(session_id)
    
    if not allowed:
        st.error(error)
        
        # Show remaining quota
        remaining = rate_limiter.get_remaining_calls(session_id)
        st.info(f"""
        **Rate Limit Info:**
        - Remaining this minute: {remaining['per_minute']}
        - Remaining this hour: {remaining['per_hour']}
        """)
    
    return allowed


async def search_videos_optimized(keyword: str, max_results: int = 20):
    """
    Search videos dengan optimized API client
    
    Args:
        keyword: Search keyword
        max_results: Maximum results
        
    Returns:
        List of videos atau None jika error
    """
    # Get API key
    api_key = get_api_key()
    
    if not api_key:
        st.error(ERROR_MESSAGES['api_key_missing'])
        return None
    
    # Check rate limit
    if not check_rate_limit():
        return None
    
    # Sanitize input
    safe_keyword = InputValidator.sanitize_keyword(keyword)
    
    try:
        # Show loading
        with st.spinner(f"🔍 Searching for '{safe_keyword}'..."):
            # Use async API client
            async with YouTubeAPIClient(api_key) as client:
                videos = await client.search_videos(
                    safe_keyword,
                    max_results=max_results,
                    use_cache=settings.ENABLE_CACHING
                )
                
                # Get video IDs
                video_ids = [
                    v['id']['videoId'] 
                    for v in videos 
                    if 'videoId' in v.get('id', {})
                ]
                
                # Get detailed stats
                if video_ids:
                    stats = await client.get_video_stats(
                        video_ids,
                        use_cache=settings.ENABLE_CACHING
                    )
                    
                    # Show client stats
                    client_stats = client.get_stats()
                    if client_stats['cache_hits'] > 0:
                        st.success(f"⚡ {SUCCESS_MESSAGES['cache_hit']} - {client_stats['cache_hit_rate']} from cache")
                    
                    return stats
                
                return []
    
    except Exception as e:
        error_msg = str(e)
        
        # Handle specific errors
        if 'quota' in error_msg.lower():
            st.error(ERROR_MESSAGES['quota_exceeded'])
        elif 'network' in error_msg.lower():
            st.error(ERROR_MESSAGES['network_error'])
        else:
            st.error(f"❌ Error: {error_msg}")
        
        return None


# ===================================
# SIDEBAR
# ===================================

with st.sidebar:
    st.markdown("## ⚙️ Settings")
    
    # === API KEY INPUT ===
    st.markdown("### 🔑 YouTube API")
    
    api_key_input = st.text_input(
        "API Key:",
        type="password",
        placeholder="AIzaSy...",
        help="Get from Google Cloud Console"
    )
    
    # Validate and store API key
    if api_key_input:
        valid, error = InputValidator.validate_youtube_api_key(api_key_input)
        
        if valid:
            store_api_key(api_key_input)
            st.success("✅ Valid API Key")
        else:
            st.error(f"❌ {error}")
    
    # Show current status
    if get_api_key():
        st.info("🔒 API Key stored securely (encrypted)")
    
    st.divider()
    
    # === CACHE STATS ===
    st.markdown("### 💾 Cache Statistics")
    
    if st.button("🔄 Refresh Stats"):
        cache_stats = cache.get_stats()
        
        st.metric("Total Entries", cache_stats['total_entries'])
        st.metric("Cache Size", f"{cache_stats['total_size_mb']} MB")
        st.metric("Valid Entries", cache_stats['valid_entries'])
        
        # Show top hits
        if cache_stats['top_hits']:
            st.caption("Most Accessed:")
            for hit in cache_stats['top_hits'][:3]:
                st.text(f"• {hit['key']}: {hit['hits']} hits")
    
    # Clear cache button
    if st.button("🧹 Clear Expired Cache"):
        deleted = cache.clear_expired()
        st.success(f"✅ Deleted {deleted} expired entries")
    
    st.divider()
    
    # === RATE LIMIT INFO ===
    st.markdown("### ⏱️ Rate Limit")
    
    remaining = rate_limiter.get_remaining_calls(st.session_state.session_id)
    
    st.metric("This Minute", f"{remaining['per_minute']}/{settings.RATE_LIMIT_CALLS_PER_MINUTE}")
    st.metric("This Hour", f"{remaining['per_hour']}/{settings.RATE_LIMIT_CALLS_PER_HOUR}")


# ===================================
# MAIN HEADER
# ===================================

st.markdown("""
<div style='text-align: center; color: white; margin-bottom: 2rem;'>
    <h1 style='font-size: 3.5rem; font-weight: 800;'>🚀 YouTube VidIQ Clone</h1>
    <p style='color: #ddd; font-size: 1.2rem;'>Optimized & Secure</p>
    <p style='color: #aaa; font-size: 0.9rem;'>
        ✅ Rate Limited | ✅ Cached | ✅ Encrypted | ✅ Validated
    </p>
</div>
""", unsafe_allow_html=True)


# ===================================
# TABS
# ===================================

tab1, tab2, tab3 = st.tabs([
    "🔍 Keyword Research",
    "✏️ Title Optimizer",
    "📊 System Status"
])

# ===================================
# TAB 1: KEYWORD RESEARCH
# ===================================

with tab1:
    st.markdown("### 🔍 Keyword Research & Analysis")
    
    col_input, col_btn = st.columns([3, 1])
    
    with col_input:
        keyword = st.text_input(
            "Enter Keyword:",
            placeholder="e.g., python tutorial",
            key="keyword_input"
        )
    
    with col_btn:
        st.write("")
        st.write("")
        analyze_btn = st.button("🚀 Analyze", type="primary")
    
    if analyze_btn and keyword:
        # Validate input
        safe_keyword = InputValidator.sanitize_keyword(keyword)
        
        if not safe_keyword:
            st.error(ERROR_MESSAGES['invalid_input'])
        else:
            # Run async search
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            results = loop.run_until_complete(
                search_videos_optimized(safe_keyword, max_results=20)
            )
            
            if results:
                st.success(f"✅ Found {len(results)} videos!")
                
                # Display results
                for idx, video in enumerate(results[:10], 1):
                    snippet = video.get('snippet', {})
                    stats = video.get('statistics', {})
                    
                    with st.container():
                        col_num, col_content = st.columns([1, 9])
                        
                        with col_num:
                            st.markdown(f"### #{idx}")
                        
                        with col_content:
                            st.markdown(f"**{snippet.get('title', 'N/A')}**")
                            
                            col_views, col_likes, col_comments = st.columns(3)
                            
                            with col_views:
                                views = int(stats.get('viewCount', 0))
                                st.metric("Views", f"{views:,}")
                            
                            with col_likes:
                                likes = int(stats.get('likeCount', 0))
                                st.metric("Likes", f"{likes:,}")
                            
                            with col_comments:
                                comments = int(stats.get('commentCount', 0))
                                st.metric("Comments", f"{comments:,}")
                        
                        st.divider()


# ===================================
# TAB 2: TITLE OPTIMIZER
# ===================================

with tab2:
    st.markdown("### ✏️ Title SEO Optimizer")
    
    title_input = st.text_input(
        "Your Title:",
        placeholder="Enter your video title...",
        max_chars=500
    )
    
    keyword_input = st.text_input(
        "Target Keyword:",
        placeholder="e.g., python"
    )
    
    if st.button("🔍 Analyze Title", type="primary"):
        if not title_input:
            st.warning("⚠️ Please enter a title")
        else:
            # Sanitize inputs
            safe_title = InputValidator.sanitize_title(title_input)
            safe_keyword = InputValidator.sanitize_keyword(keyword_input) if keyword_input else ""
            
            # Simple analysis (dapat dipindah ke services/analyzer_service.py)
            score = 0
            checks = []
            
            # Length check
            title_len = len(safe_title)
            if 40 <= title_len <= 70:
                score += 25
                checks.append(("success", f"✅ Perfect length ({title_len} chars)"))
            else:
                checks.append(("warning", f"⚠️ Length: {title_len} chars"))
            
            # Keyword check
            if safe_keyword and safe_keyword.lower() in safe_title.lower():
                score += 20
                checks.append(("success", "✅ Keyword present"))
            elif safe_keyword:
                checks.append(("error", "❌ Keyword missing"))
            
            # Power words check
            found_power = [pw for pw in POWER_WORDS if pw.lower() in safe_title.lower()]
            if found_power:
                score += 15
                checks.append(("success", f"✅ Power words: {', '.join(found_power[:2])}"))
            
            # Display score
            st.markdown("---")
            
            if score >= 60:
                color = "#10b981"
                grade = "A"
            elif score >= 40:
                color = "#f59e0b"
                grade = "B"
            else:
                color = "#ef4444"
                grade = "C"
            
            st.markdown(f"""
            <div style='background: {color}22; padding: 1.5rem; border-radius: 10px; border-left: 5px solid {color};'>
                <h2 style='color: {color}; margin: 0;'>SEO Score: {score}/100</h2>
                <p style='color: #666; margin: 0.5rem 0 0 0;'>Grade {grade}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Display checks
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            for status, message in checks:
                if status == "success":
                    st.success(message)
                elif status == "warning":
                    st.warning(message)
                else:
                    st.error(message)


# ===================================
# TAB 3: SYSTEM STATUS
# ===================================

with tab3:
    st.markdown("### 📊 System Status & Performance")
    
    # Cache stats
    st.markdown("#### 💾 Cache Performance")
    cache_stats = cache.get_stats()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Entries", cache_stats['total_entries'])
    
    with col2:
        st.metric("Cache Size", f"{cache_stats['total_size_mb']} MB")
    
    with col3:
        st.metric("Valid Entries", cache_stats['valid_entries'])
    
    # Rate limit status
    st.markdown("---")
    st.markdown("#### ⏱️ Rate Limit Status")
    
    remaining = rate_limiter.get_remaining_calls(st.session_state.session_id)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            "Per Minute",
            f"{remaining['per_minute']}/{settings.RATE_LIMIT_CALLS_PER_MINUTE}"
        )
    
    with col2:
        st.metric(
            "Per Hour",
            f"{remaining['per_hour']}/{settings.RATE_LIMIT_CALLS_PER_HOUR}"
        )
    
    # System info
    st.markdown("---")
    st.markdown("#### ⚙️ System Configuration")
    
    st.json({
        "Cache Enabled": settings.ENABLE_CACHING,
        "Rate Limiting": settings.ENABLE_RATE_LIMITING,
        "Analytics": settings.ENABLE_ANALYTICS,
        "Cache TTL": f"{settings.CACHE_DEFAULT_TTL}s",
        "Async Workers": settings.ASYNC_WORKERS,
        "Batch Size": settings.BATCH_SIZE
    })
    
    # Maintenance actions
    st.markdown("---")
    st.markdown("#### 🛠️ Maintenance")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🧹 Clear Expired Cache"):
            deleted = cache.clear_expired()
            st.success(f"Deleted {deleted} entries")
    
    with col2:
        if st.button("🔧 Vacuum Database"):
            cache.vacuum()
            st.success("Database optimized!")
    
    with col3:
        if st.button("♻️ Clear All Cache"):
            if st.checkbox("Confirm clear all"):
                cache.clear_all()
                st.success("All cache cleared!")


# ===================================
# FOOTER
# ===================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: white; padding: 1.5rem;'>
    <p style='font-size: 1.1rem; font-weight: bold;'>🚀 YouTube VidIQ Clone - Optimized</p>
    <p style='font-size: 0.9rem; opacity: 0.8;'>
        Secure • Fast • Reliable
    </p>
    <p style='font-size: 0.8rem; opacity: 0.6;'>
        Session ID: {st.session_state.session_id[:8]}...
    </p>
</div>
""", unsafe_allow_html=True)