"""
Input Validation Module
Validasi semua input user untuk keamanan
"""

import re
from typing import Tuple, Optional
from config.constants import PATTERNS

class InputValidator:
    """
    Kelas untuk validasi input dari user
    Mencegah injection attacks dan bad input
    """
    
    @staticmethod
    def validate_youtube_api_key(api_key: str) -> Tuple[bool, Optional[str]]:
        """
        Validasi YouTube API key
        
        Args:
            api_key: API key yang akan divalidasi
            
        Returns:
            (valid, error_message) - (True, None) jika valid
            
        Example:
            >>> valid, error = InputValidator.validate_youtube_api_key("AIzaSy...")
            >>> if not valid:
            >>>     print(error)
        """
        # Check jika kosong
        if not api_key:
            return False, "API key is required"
        
        # Check panjang minimum
        if len(api_key) < 30:
            return False, "API key is too short (minimum 30 characters)"
        
        # Check format (YouTube API keys start with AIza)
        if not api_key.startswith('AIza'):
            return False, "Invalid YouTube API key format (should start with 'AIza')"
        
        # Check karakter yang diperbolehkan
        if not re.match(r'^[A-Za-z0-9_-]+$', api_key):
            return False, "API key contains invalid characters"
        
        return True, None
    
    @staticmethod
    def validate_gemini_api_key(api_key: str) -> Tuple[bool, Optional[str]]:
        """
        Validasi Gemini API key
        
        Args:
            api_key: API key yang akan divalidasi
            
        Returns:
            (valid, error_message)
        """
        if not api_key:
            return False, "Gemini API key is required"
        
        if len(api_key) < 30:
            return False, "Gemini API key is too short"
        
        # Gemini keys biasanya start dengan AIza juga (Google product)
        if not api_key.startswith('AIza'):
            return False, "Invalid Gemini API key format"
        
        return True, None
    
    @staticmethod
    def sanitize_keyword(keyword: str, max_length: int = 200) -> str:
        """
        Bersihkan keyword dari karakter berbahaya
        
        Args:
            keyword: Keyword yang akan dibersihkan
            max_length: Panjang maksimum
            
        Returns:
            Keyword yang sudah dibersihkan
            
        Example:
            >>> safe = InputValidator.sanitize_keyword("python<script>alert(1)</script>")
            >>> print(safe)  # Output: "pythonscriptalert1script"
        """
        # Remove dangerous characters (< > " ' ; \)
        sanitized = re.sub(r'[<>"\';\\]', '', keyword)
        
        # Remove excessive whitespace
        sanitized = re.sub(r'\s+', ' ', sanitized)
        
        # Trim and limit length
        sanitized = sanitized.strip()[:max_length]
        
        return sanitized
    
    @staticmethod
    def sanitize_title(title: str, max_length: int = 500) -> str:
        """
        Bersihkan title video dari karakter berbahaya
        Title boleh punya lebih banyak karakter special (emoji, dll)
        
        Args:
            title: Title yang akan dibersihkan
            max_length: Panjang maksimum
            
        Returns:
            Title yang sudah dibersihkan
        """
        # Hanya remove karakter yang really dangerous
        sanitized = re.sub(r'[<>"\';]', '', title)
        
        # Trim dan limit
        sanitized = sanitized.strip()[:max_length]
        
        return sanitized
    
    @staticmethod
    def validate_channel_id(channel_id: str) -> Tuple[bool, Optional[str]]:
        """
        Validasi YouTube Channel ID
        
        Args:
            channel_id: Channel ID yang akan divalidasi
            
        Returns:
            (valid, error_message)
            
        Example:
            >>> valid, err = InputValidator.validate_channel_id("UC_x5XG1OV2P6uZZ5FSM9Ttw")
            >>> if valid:
            >>>     print("Valid channel ID!")
        """
        if not channel_id:
            return False, "Channel ID is required"
        
        # YouTube channel IDs always start with UC
        if not channel_id.startswith('UC'):
            return False, "Channel ID must start with 'UC'"
        
        # YouTube channel IDs are always 24 characters
        if len(channel_id) != 24:
            return False, f"Invalid channel ID length (got {len(channel_id)}, expected 24)"
        
        # Check pattern
        if not PATTERNS['youtube_channel_id'].match(channel_id):
            return False, "Invalid channel ID format"
        
        return True, None
    
    @staticmethod
    def validate_video_id(video_id: str) -> Tuple[bool, Optional[str]]:
        """
        Validasi YouTube Video ID
        
        Args:
            video_id: Video ID yang akan divalidasi
            
        Returns:
            (valid, error_message)
        """
        if not video_id:
            return False, "Video ID is required"
        
        # YouTube video IDs are 11 characters
        if len(video_id) != 11:
            return False, f"Invalid video ID length (got {len(video_id)}, expected 11)"
        
        # Check pattern
        if not PATTERNS['youtube_video_id'].match(video_id):
            return False, "Invalid video ID format"
        
        return True, None
    
    @staticmethod
    def validate_number_range(value: int, min_val: int, max_val: int, name: str = "Value") -> Tuple[bool, Optional[str]]:
        """
        Validasi angka dalam range tertentu
        
        Args:
            value: Nilai yang akan divalidasi
            min_val: Nilai minimum
            max_val: Nilai maximum
            name: Nama field (untuk error message)
            
        Returns:
            (valid, error_message)
            
        Example:
            >>> valid, err = InputValidator.validate_number_range(5, 1, 10, "Page size")
            >>> if not valid:
            >>>     print(err)
        """
        try:
            value = int(value)
        except (ValueError, TypeError):
            return False, f"{name} must be a number"
        
        if value < min_val or value > max_val:
            return False, f"{name} must be between {min_val} and {max_val}"
        
        return True, None
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, Optional[str]]:
        """
        Validasi format email
        
        Args:
            email: Email yang akan divalidasi
            
        Returns:
            (valid, error_message)
        """
        if not email:
            return False, "Email is required"
        
        if not PATTERNS['email'].match(email):
            return False, "Invalid email format"
        
        return True, None
    
    @staticmethod
    def validate_url(url: str) -> Tuple[bool, Optional[str]]:
        """
        Validasi format URL
        
        Args:
            url: URL yang akan divalidasi
            
        Returns:
            (valid, error_message)
        """
        if not url:
            return False, "URL is required"
        
        if not PATTERNS['url'].match(url):
            return False, "Invalid URL format"
        
        return True, None
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Bersihkan nama file dari karakter berbahaya
        
        Args:
            filename: Nama file yang akan dibersihkan
            
        Returns:
            Nama file yang aman
            
        Example:
            >>> safe = InputValidator.sanitize_filename("my file/\\<>:.txt")
            >>> print(safe)  # Output: "my_file.txt"
        """
        # Remove dangerous characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '', filename)
        
        # Replace spaces with underscores
        sanitized = sanitized.replace(' ', '_')
        
        # Remove multiple underscores
        sanitized = re.sub(r'_+', '_', sanitized)
        
        # Trim
        sanitized = sanitized.strip('_')
        
        # Limit length
        if len(sanitized) > 255:
            name, ext = sanitized.rsplit('.', 1) if '.' in sanitized else (sanitized, '')
            sanitized = name[:250] + ('.' + ext if ext else '')
        
        return sanitized or 'unnamed'


# === USAGE EXAMPLES ===
if __name__ == "__main__":
    """
    Test/Demo untuk validators
    Run: python utils/validators.py
    """
    
    print("🧪 Testing Validators...\n")
    
    # Test 1: YouTube API Key
    print("1️⃣ Testing YouTube API Key:")
    test_keys = [
        "AIzaSyAbc123_valid-key-here-123",  # Valid
        "AIza",  # Too short
        "InvalidKey123",  # Wrong format
        ""  # Empty
    ]
    
    for key in test_keys:
        valid, error = InputValidator.validate_youtube_api_key(key)
        status = "✅ VALID" if valid else f"❌ INVALID: {error}"
        print(f"  {key[:20]}... → {status}")
    
    # Test 2: Sanitize Keyword
    print("\n2️⃣ Testing Keyword Sanitization:")
    dangerous_keywords = [
        "python tutorial",
        "python<script>alert(1)</script>",
        "test';DROP TABLE users;--",
        "   spaces   everywhere   "
    ]
    
    for keyword in dangerous_keywords:
        safe = InputValidator.sanitize_keyword(keyword)
        print(f"  '{keyword}' → '{safe}'")
    
    # Test 3: Channel ID
    print("\n3️⃣ Testing Channel ID:")
    test_channels = [
        "UC_x5XG1OV2P6uZZ5FSM9Ttw",  # Valid
        "UCInvalidID",  # Too short
        "XX_x5XG1OV2P6uZZ5FSM9Ttw",  # Wrong prefix
    ]
    
    for channel_id in test_channels:
        valid, error = InputValidator.validate_channel_id(channel_id)
        status = "✅ VALID" if valid else f"❌ INVALID: {error}"
        print(f"  {channel_id} → {status}")
    
    print("\n✅ All tests complete!")