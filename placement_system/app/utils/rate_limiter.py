"""
Production-Grade Rate Limiter
Redis-based rate limiting with fallback to in-memory
"""
from functools import wraps
from flask import request, jsonify, current_app
from datetime import datetime, timedelta
import hashlib


class RateLimiter:
    """Redis-based rate limiter with in-memory fallback"""
    
    def __init__(self, app=None):
        self.app = app
        self.redis_client = None
        self.memory_store = {}  # Fallback for when Redis unavailable
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize with Flask app"""
        self.app = app
        
        # Try to initialize Redis
        try:
            import redis
            redis_url = app.config.get('REDIS_URL')
            if redis_url:
                self.redis_client = redis.from_url(redis_url, decode_responses=True)
                # Test connection
                self.redis_client.ping()
                app.logger.info('Rate limiter: Redis connected successfully')
            else:
                app.logger.warning('Rate limiter: No REDIS_URL configured, using in-memory fallback')
        except (ImportError, Exception) as e:
            app.logger.warning(f'Rate limiter: Redis unavailable ({str(e)}), using in-memory fallback')
            self.redis_client = None
    
    def _get_identifier(self) -> str:
        """Get unique identifier for rate limiting (IP + endpoint)"""
        ip = request.remote_addr or 'unknown'
        endpoint = request.endpoint or 'unknown'
        user_agent = request.headers.get('User-Agent', '')[:50]
        
        # Create hash to keep key short
        identifier = f"{ip}:{endpoint}:{user_agent}"
        return hashlib.md5(identifier.encode()).hexdigest()
    
    def _check_redis_limit(self, key: str, limit: int, period: int) -> tuple:
        """
        Check rate limit using Redis
        
        Returns:
            Tuple of (is_allowed, current_count, reset_time)
        """
        try:
            pipeline = self.redis_client.pipeline()
            now = datetime.utcnow().timestamp()
            window_start = now - period
            
            # Remove old entries
            pipeline.zremrangebyscore(key, 0, window_start)
            # Count requests in current window
            pipeline.zcard(key)
            # Add current request
            pipeline.zadd(key, {str(now): now})
            # Set expiry
            pipeline.expire(key, period)
            
            results = pipeline.execute()
            current_count = results[1]
            
            is_allowed = current_count < limit
            reset_time = int(now + period)
            
            return is_allowed, current_count, reset_time
        except Exception as e:
            current_app.logger.error(f'Redis rate limit error: {e}')
            # Fallback to memory on error
            return self._check_memory_limit(key, limit, period)
    
    def _check_memory_limit(self, key: str, limit: int, period: int) -> tuple:
        """
        Check rate limit using in-memory store (fallback)
        
        Returns:
            Tuple of (is_allowed, current_count, reset_time)
        """
        now = datetime.utcnow()
        
        if key not in self.memory_store:
            self.memory_store[key] = []
        
        # Remove expired entries
        cutoff = now - timedelta(seconds=period)
        self.memory_store[key] = [
            timestamp for timestamp in self.memory_store[key]
            if timestamp > cutoff
        ]
        
        current_count = len(self.memory_store[key])
        is_allowed = current_count < limit
        
        if is_allowed:
            self.memory_store[key].append(now)
        
        reset_time = int((now + timedelta(seconds=period)).timestamp())
        
        return is_allowed, current_count, reset_time
    
    def limit(self, limit_string: str):
        """
        Rate limit decorator
        
        Args:
            limit_string: Format "X per Y" e.g., "5 per minute", "100 per hour"
        
        Example:
            @rate_limiter.limit("5 per minute")
            def login():
                ...
        """
        def decorator(f):
            @wraps(f)
            def wrapped(*args, **kwargs):
                # Parse limit string
                parts = limit_string.split()
                if len(parts) != 3 or parts[1] != 'per':
                    raise ValueError(f'Invalid limit format: {limit_string}')
                
                limit = int(parts[0])
                unit = parts[2].lower()
                
                # Convert to seconds
                period_map = {
                    'second': 1,
                    'minute': 60,
                    'hour': 3600,
                    'day': 86400
                }
                period = period_map.get(unit, period_map.get(unit[:-1]))  # Handle plural
                
                if not period:
                    raise ValueError(f'Invalid time unit: {unit}')
                
                # Generate key
                identifier = self._get_identifier()
                key = f'rate_limit:{identifier}'
                
                # Check limit
                if self.redis_client:
                    is_allowed, current_count, reset_time = self._check_redis_limit(key, limit, period)
                else:
                    is_allowed, current_count, reset_time = self._check_memory_limit(key, limit, period)
                
                # Add rate limit headers
                from flask import make_response
                response = None
                
                if not is_allowed:
                    response = jsonify({
                        'error': 'Rate limit exceeded',
                        'message': f'Too many requests. Limit is {limit} per {unit}.',
                        'retry_after': reset_time
                    })
                    response.status_code = 429
                else:
                    response = make_response(f(*args, **kwargs))
                
                # Add headers
                response.headers['X-RateLimit-Limit'] = str(limit)
                response.headers['X-RateLimit-Remaining'] = str(max(0, limit - current_count - 1))
                response.headers['X-RateLimit-Reset'] = str(reset_time)
                
                return response
            
            return wrapped
        return decorator


# Global rate limiter instance
rate_limiter = RateLimiter()
