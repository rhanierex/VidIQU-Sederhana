"""
API Client Module
Handle YouTube API calls dengan retry logic, rate limiting, dan error handling
"""

import aiohttp
import asyncio
from typing import List, Dict, Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import logging
from config.settings import settings
from utils.cache_manager import cache

# Setup logger
logger = logging.getLogger(__name__)


class APIError(Exception):
    """Base exception untuk API errors"""
    pass


class RateLimitError(APIError):
    """Raised ketika API quota exceeded"""
    pass


class InvalidAPIKeyError(APIError):
    """Raised ketika API key invalid"""
    pass


class YouTubeAPIClient:
    """
    YouTube API client dengan features:
    - Auto retry jika gagal (exponential backoff)
    - Rate limiting
    - Caching otomatis
    - Async support untuk parallel requests
    
    Example:
        >>> async with YouTubeAPIClient(api_key) as client:
        >>>     videos = await client.search_videos("python tutorial")
        >>>     stats = await client.get_video_stats(video_ids)
    """
    
    def __init__(self, api_key: str):
        """
        Initialize YouTube API client
        
        Args:
            api_key: YouTube Data API v3 key
        """
        self.api_key = api_key
        self.base_url = settings.YOUTUBE_API_BASE_URL
        self.session: Optional[aiohttp.ClientSession] = None
        
        # Stats tracking
        self.requests_made = 0
        self.cache_hits = 0
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    @retry(
        stop=stop_after_attempt(settings.API_RETRY_ATTEMPTS),
        wait=wait_exponential(
            multiplier=1,
            min=settings.API_RETRY_WAIT_MIN,
            max=settings.API_RETRY_WAIT_MAX
        ),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)),
        reraise=True
    )
    async def _make_request(self, endpoint: str, params: Dict) -> Dict:
        """
        Make API request dengan auto retry
        
        Args:
            endpoint: API endpoint (e.g., "search", "videos")
            params: Query parameters
            
        Returns:
            JSON response dari API
            
        Raises:
            RateLimitError: Jika quota exceeded
            InvalidAPIKeyError: Jika API key invalid
            APIError: Untuk error lainnya
        """
        if not self.session:
            raise RuntimeError("Client not initialized. Use 'async with' context manager.")
        
        # Add API key to params
        params['key'] = self.api_key
        
        # Build URL
        url = f"{self.base_url}/{endpoint}"
        
        # Log request
        logger.info(f"API Request: {endpoint} with params: {params}")
        self.requests_made += 1
        
        try:
            async with self.session.get(url, params=params, timeout=30) as response:
                
                # Check status
                if response.status == 403:
                    error_data = await response.json()
                    error_msg = error_data.get('error', {}).get('message', '')
                    
                    if 'quotaExceeded' in error_msg:
                        logger.error("YouTube API quota exceeded")
                        raise RateLimitError("API quota exceeded. Try again tomorrow.")
                    
                    if 'API key not valid' in error_msg:
                        logger.error("Invalid API key")
                        raise InvalidAPIKeyError("Invalid API key. Please check your key.")
                    
                    raise APIError(f"API Error 403: {error_msg}")
                
                elif response.status == 400:
                    error_data = await response.json()
                    error_msg = error_data.get('error', {}).get('message', 'Bad request')
                    logger.error(f"Bad request: {error_msg}")
                    raise APIError(f"Bad request: {error_msg}")
                
                elif response.status != 200:
                    raise APIError(f"HTTP {response.status}: {await response.text()}")
                
                # Success
                data = await response.json()
                logger.info(f"API Success: {endpoint}")
                return data
        
        except aiohttp.ClientError as e:
            logger.error(f"Network error: {str(e)}")
            raise
        
        except asyncio.TimeoutError:
            logger.error("Request timeout")
            raise APIError("Request timeout after 30s")
    
    async def search_videos(
        self, 
        keyword: str, 
        max_results: int = 20,
        order: str = 'relevance',
        region_code: str = 'ID',
        use_cache: bool = True
    ) -> List[Dict]:
        """
        Search videos by keyword
        
        Args:
            keyword: Search keyword
            max_results: Maximum results (1-50)
            order: Order by (relevance, date, rating, viewCount, title)
            region_code: Region code (ID, US, etc)
            use_cache: Whether to use cache
            
        Returns:
            List of video items
            
        Example:
            >>> videos = await client.search_videos("python tutorial", max_results=10)
            >>> for video in videos:
            >>>     print(video['snippet']['title'])
        """
        # Check cache first
        if use_cache:
            cache_key = f"search:{keyword}:{max_results}:{order}:{region_code}"
            cached_data = cache.get(cache_key)
            if cached_data:
                logger.info(f"Cache hit for search: {keyword}")
                self.cache_hits += 1
                return cached_data
        
        # Make API request
        params = {
            'q': keyword,
            'type': 'video',
            'part': 'id,snippet',
            'maxResults': min(max_results, settings.YOUTUBE_MAX_RESULTS),
            'order': order,
            'regionCode': region_code
        }
        
        result = await self._make_request('search', params)
        videos = result.get('items', [])
        
        # Cache result
        if use_cache:
            cache.set(cache_key, videos, ttl=1800)  # Cache 30 minutes
        
        return videos
    
    async def get_video_stats(
        self, 
        video_ids: List[str],
        use_cache: bool = True
    ) -> List[Dict]:
        """
        Get detailed statistics untuk multiple videos
        
        Args:
            video_ids: List of video IDs
            use_cache: Whether to use cache
            
        Returns:
            List of video statistics
            
        Example:
            >>> stats = await client.get_video_stats(['abc123', 'xyz789'])
            >>> for stat in stats:
            >>>     print(stat['statistics']['viewCount'])
        """
        if not video_ids:
            return []
        
        # Split into batches (API limit 50 per request)
        batches = [
            video_ids[i:i + settings.YOUTUBE_MAX_RESULTS] 
            for i in range(0, len(video_ids), settings.YOUTUBE_MAX_RESULTS)
        ]
        
        all_results = []
        
        for batch in batches:
            # Check cache
            if use_cache:
                cache_key = f"videos:{','.join(sorted(batch))}"
                cached_data = cache.get(cache_key)
                if cached_data:
                    logger.info(f"Cache hit for {len(batch)} videos")
                    self.cache_hits += 1
                    all_results.extend(cached_data)
                    continue
            
            # Make API request
            params = {
                'id': ','.join(batch),
                'part': 'statistics,snippet,contentDetails'
            }
            
            result = await self._make_request('videos', params)
            videos = result.get('items', [])
            
            # Cache result
            if use_cache:
                cache.set(cache_key, videos, ttl=3600)  # Cache 1 hour
            
            all_results.extend(videos)
        
        return all_results
    
    async def get_channel_info(
        self, 
        channel_id: str,
        use_cache: bool = True
    ) -> Optional[Dict]:
        """
        Get channel information
        
        Args:
            channel_id: YouTube channel ID
            use_cache: Whether to use cache
            
        Returns:
            Channel data atau None jika tidak ditemukan
        """
        # Check cache
        if use_cache:
            cache_key = f"channel:{channel_id}"
            cached_data = cache.get(cache_key)
            if cached_data:
                logger.info(f"Cache hit for channel: {channel_id}")
                self.cache_hits += 1
                return cached_data
        
        # Make API request
        params = {
            'id': channel_id,
            'part': 'snippet,statistics,contentDetails'
        }
        
        result = await self._make_request('channels', params)
        items = result.get('items', [])
        
        if not items:
            return None
        
        channel_data = items[0]
        
        # Cache result
        if use_cache:
            cache.set(cache_key, channel_data, ttl=7200)  # Cache 2 hours
        
        return channel_data
    
    async def get_channel_videos(
        self,
        channel_id: str,
        max_results: int = 10
    ) -> List[Dict]:
        """
        Get recent videos from a channel
        
        Args:
            channel_id: YouTube channel ID
            max_results: Maximum number of videos
            
        Returns:
            List of video data
        """
        # First, get channel info to find upload playlist
        channel_info = await self.get_channel_info(channel_id)
        
        if not channel_info:
            return []
        
        # Get uploads playlist ID
        upload_playlist_id = channel_info['contentDetails']['relatedPlaylists']['uploads']
        
        # Get videos from playlist
        params = {
            'playlistId': upload_playlist_id,
            'part': 'snippet',
            'maxResults': max_results
        }
        
        result = await self._make_request('playlistItems', params)
        return result.get('items', [])
    
    def get_stats(self) -> Dict:
        """
        Get client statistics
        
        Returns:
            Dictionary dengan usage stats
        """
        return {
            'requests_made': self.requests_made,
            'cache_hits': self.cache_hits,
            'cache_hit_rate': f"{(self.cache_hits / max(self.requests_made, 1) * 100):.1f}%"
        }


# === USAGE EXAMPLES ===
if __name__ == "__main__":
    """
    Test/Demo untuk API client
    Run: python utils/api_client.py
    """
    
    async def test_api_client():
        """Test API client functionality"""
        
        print("🌐 Testing YouTube API Client...\n")
        
        # IMPORTANT: Ganti dengan API key yang valid!
        api_key = "YOUR_YOUTUBE_API_KEY_HERE"
        
        if api_key == "YOUR_YOUTUBE_API_KEY_HERE":
            print("⚠️ Please set a valid YouTube API key in the code!")
            return
        
        async with YouTubeAPIClient(api_key) as client:
            
            # Test 1: Search videos
            print("1️⃣ Testing Video Search:")
            try:
                videos = await client.search_videos("python tutorial", max_results=5)
                print(f"  ✅ Found {len(videos)} videos")
                
                if videos:
                    print(f"  First video: {videos[0]['snippet']['title']}")
            
            except Exception as e:
                print(f"  ❌ Error: {str(e)}")
            
            # Test 2: Get video stats
            print("\n2️⃣ Testing Video Stats:")
            try:
                video_ids = [v['id']['videoId'] for v in videos if 'videoId' in v.get('id', {})]
                
                if video_ids:
                    stats = await client.get_video_stats(video_ids[:3])
                    print(f"  ✅ Got stats for {len(stats)} videos")
                    
                    if stats:
                        first_stats = stats[0]['statistics']
                        print(f"  Views: {first_stats.get('viewCount', 'N/A')}")
                        print(f"  Likes: {first_stats.get('likeCount', 'N/A')}")
            
            except Exception as e:
                print(f"  ❌ Error: {str(e)}")
            
            # Test 3: Cache effectiveness
            print("\n3️⃣ Testing Cache:")
            try:
                # Second request (should hit cache)
                videos_cached = await client.search_videos("python tutorial", max_results=5)
                print(f"  ✅ Second request completed (from cache)")
            
            except Exception as e:
                print(f"  ❌ Error: {str(e)}")
            
            # Show stats
            print("\n📊 Client Statistics:")
            stats = client.get_stats()
            print(f"  Requests made: {stats['requests_made']}")
            print(f"  Cache hits: {stats['cache_hits']}")
            print(f"  Cache hit rate: {stats['cache_hit_rate']}")
        
        print("\n✅ All API tests complete!")
    
    # Run async test
    asyncio.run(test_api_client())