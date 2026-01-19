"""
Constants used throughout the application
Semua konstanta seperti POWER_WORDS, EMOJIS, dll ada di sini
"""

# === POWER WORDS DATABASE ===
# Kata-kata yang terbukti meningkatkan CTR
POWER_WORDS = [
    "ULTIMATE", "SECRET", "EXPOSED", "PROVEN", "SHOCKING",
    "AMAZING", "INCREDIBLE", "PERFECT", "BEST", "WORST",
    "COMPLETE", "FULL", "MASTER", "EXPERT", "PROFESSIONAL",
    "EASY", "SIMPLE", "QUICK", "FAST", "INSTANT",
    "ADVANCED", "PREMIUM", "EXCLUSIVE", "LIMITED", "RARE",
    "GUARANTEED", "TESTED", "VERIFIED", "CERTIFIED", "OFFICIAL",
    "FREE", "BONUS", "EXTRA", "SPECIAL", "UNIQUE",
    "TOP", "TRENDING", "VIRAL", "POPULAR", "FAMOUS",
    "NEW", "LATEST", "UPDATED", "FRESH", "MODERN",
    "POWERFUL", "EFFECTIVE", "EFFICIENT", "OPTIMIZED", "ENHANCED"
]

# === VIRAL EMOJIS ===
# Emoji yang sering digunakan di video viral
VIRAL_EMOJIS = [
    "🔥", "😱", "🔴", "✅", "❌", "🎵", "⚠️", "⚡", "🚀", "💰",
    "💯", "🤯", "😭", "😡", "😴", "🌙", "✨", "💤", "🌧️", "🎹",
    "👀", "💪", "🎯", "⭐", "🏆", "📈", "🎬", "🎥", "📱", "💻",
    "🔊", "🎧", "🎤", "🎸", "🎮", "🎲", "🎰", "🎪", "🎨", "🖼️",
    "📚", "📖", "✏️", "📝", "💡", "🔑", "🔓", "🔒", "🛡️", "⚔️"
]

# === STOP WORDS ===
# Kata-kata yang tidak penting untuk SEO
STOP_WORDS = {
    # English stop words
    "the", "and", "or", "for", "to", "in", "on", "at", "by", "with",
    "a", "an", "is", "it", "of", "that", "this", "video", "i", "you",
    "me", "we", "my", "your", "he", "she", "they", "them", "his", "her",
    "as", "be", "was", "were", "been", "being", "have", "has", "had",
    "do", "does", "did", "will", "would", "should", "could", "may", "might",
    "must", "can", "are", "am", "was", "from", "into", "through", "during",
    
    # Common video-related words
    "video", "youtube", "channel", "subscribe", "like", "comment", "share",
    "watch", "tutorial", "guide", "how", "what", "when", "where", "why",
    "who", "which", "free", "new", "get", "make", "learn", "see"
}

# === ENGAGEMENT WORDS ===
# Kata-kata yang mendorong interaksi
ENGAGEMENT_WORDS = [
    "HOW TO", "TUTORIAL", "GUIDE", "TIPS", "TRICKS", "HACKS",
    "STEP BY STEP", "BEGINNER", "ADVANCED", "COMPLETE GUIDE",
    "EVERYTHING YOU NEED", "ALL YOU NEED", "MUST KNOW", "NEED TO KNOW",
    "BEFORE YOU", "AFTER YOU", "YOU NEED", "YOU SHOULD", "YOU MUST",
    "WATCH THIS", "DON'T MISS", "CHECK THIS OUT", "AMAZING RESULTS"
]

# === CLICKBAIT PATTERNS ===
# Pola judul yang terbukti menarik klik (gunakan dengan bijak!)
CLICKBAIT_PATTERNS = [
    "{NUMBER} {KEYWORD} That Will {BENEFIT}",
    "How to {KEYWORD} in {TIME_PERIOD}",
    "{POWER_WORD} {KEYWORD} {EMOJI}",
    "The {POWER_WORD} Guide to {KEYWORD}",
    "{KEYWORD}: {POWER_WORD} {YEAR} {EMOJI}",
    "Why {KEYWORD} is {POWER_WORD}",
    "{KEYWORD} vs {KEYWORD}: Which is Better?",
    "I Tried {KEYWORD} for {TIME_PERIOD} - Here's What Happened",
    "{NUMBER} Mistakes Everyone Makes with {KEYWORD}",
    "The Truth About {KEYWORD} Nobody Tells You"
]

# === TIME PERIODS ===
# Periode waktu yang sering digunakan
TIME_PERIODS = [
    "24 Hours", "7 Days", "30 Days", "1 Month", "3 Months", "1 Year",
    "5 Minutes", "10 Minutes", "1 Hour", "Today", "This Week", "This Month"
]

# === BENEFITS ===
# Manfaat yang menarik untuk judul
BENEFITS = [
    "Change Your Life", "Make You Rich", "Save You Time", "Save You Money",
    "Blow Your Mind", "Shock You", "Make You Better", "Help You Win",
    "Transform Your", "Improve Your", "Boost Your", "Increase Your"
]

# === NUMBERS ===
# Angka yang sering muncul di video viral
VIRAL_NUMBERS = [3, 5, 7, 10, 15, 20, 25, 50, 100]

# === VIDEO CATEGORIES ===
# Kategori video YouTube
VIDEO_CATEGORIES = {
    1: "Film & Animation",
    2: "Autos & Vehicles",
    10: "Music",
    15: "Pets & Animals",
    17: "Sports",
    19: "Travel & Events",
    20: "Gaming",
    22: "People & Blogs",
    23: "Comedy",
    24: "Entertainment",
    25: "News & Politics",
    26: "Howto & Style",
    27: "Education",
    28: "Science & Technology",
    29: "Nonprofits & Activism"
}

# === NICHES ===
# Niche populer di YouTube
POPULAR_NICHES = [
    "gaming", "tech", "cooking", "music", "fitness", "education",
    "entertainment", "business", "lifestyle", "travel", "fashion",
    "beauty", "health", "finance", "motivation", "art", "comedy",
    "vlog", "review", "tutorial", "how-to", "DIY", "sports"
]

# === SEO SCORING WEIGHTS ===
# Bobot untuk perhitungan SEO score
SEO_WEIGHTS = {
    "length": 25,        # Panjang judul ideal
    "keyword": 20,       # Keyword placement
    "power_words": 15,   # Power words presence
    "numbers": 15,       # Numbers in title
    "emoji": 10,         # Emoji usage
    "engagement": 15     # Engagement elements
}

# === ENGAGEMENT THRESHOLDS ===
# Threshold untuk engagement rate
ENGAGEMENT_LEVELS = {
    "excellent": 5.0,    # > 5% is excellent
    "good": 2.0,         # 2-5% is good
    "average": 1.0,      # 1-2% is average
    "poor": 0.0          # < 1% is poor
}

# === TITLE LENGTH RECOMMENDATIONS ===
# Rekomendasi panjang judul
TITLE_LENGTH = {
    "min_ideal": 40,
    "max_ideal": 70,
    "min_acceptable": 30,
    "max_acceptable": 90,
    "max_display": 100  # YouTube truncates at ~100 chars
}

# === TAG LIMITS ===
TAG_LIMITS = {
    "max_tags": 20,
    "max_tag_length": 30,
    "ideal_tags": 10
}

# === DESCRIPTION TEMPLATES ===
DESCRIPTION_TEMPLATE = """🎬 {title}

📌 **About This Video:**
{about_text}

⏱️ **Timestamps:**
{timestamps}

🔥 **What You'll Learn:**
{learning_points}

💡 **Related Topics:**
{topics}

🔔 **Don't Forget to:**
• SUBSCRIBE for more {keyword} content
• LIKE if this video helped you
• COMMENT your questions below
• SHARE with anyone who needs this

📱 **Connect With Us:**
{social_links}

{hashtags}

---
© {year} | {title} | All Rights Reserved
"""

# === ERROR MESSAGES ===
ERROR_MESSAGES = {
    "api_key_invalid": "❌ Invalid API Key format",
    "api_key_missing": "⚠️ API Key required",
    "quota_exceeded": "⏸️ API quota exceeded. Try again tomorrow.",
    "rate_limit": "⏸️ Too many requests. Please slow down.",
    "no_results": "❌ No results found for this keyword",
    "network_error": "🌐 Network error. Check your connection.",
    "invalid_input": "⚠️ Invalid input. Please check your data."
}

# === SUCCESS MESSAGES ===
SUCCESS_MESSAGES = {
    "analysis_complete": "✅ Analysis complete!",
    "cache_hit": "⚡ Loaded from cache",
    "api_success": "✅ Data fetched successfully",
    "optimization_done": "🎯 Optimization complete"
}

# === ONLINE DATABASES ===
# URL untuk database online
ONLINE_DATABASES = {
    "power_words": "https://gist.githubusercontent.com/rhanierex/f2d76f11df8d550376d81b58124d3668/raw/0b58a1eb02a7cffc2261a1c8d353551f3337001c/gistfile1.txt",
    "trending_tags": None,  # Bisa ditambahkan nanti
    "viral_titles": None    # Bisa ditambahkan nanti
}

# === REGEX PATTERNS ===
import re

PATTERNS = {
    "email": re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'),
    "url": re.compile(r'^https?://[^\s]+$'),
    "youtube_video_id": re.compile(r'^[A-Za-z0-9_-]{11}$'),
    "youtube_channel_id": re.compile(r'^UC[A-Za-z0-9_-]{22}$'),
    "keyword": re.compile(r'\b[a-z]{3,}\b'),
    "number": re.compile(r'\d+')
}