import logging
import time
from django.conf import settings
from django.http import HttpResponseForbidden
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache
from django.contrib.auth.models import User
import hashlib
import ipaddress

logger = logging.getLogger(__name__)


class SecurityMiddleware(MiddlewareMixin):
    """Enhanced security middleware for the application"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        super().__init__(get_response)
    
    def process_request(self, request):
        """Process incoming requests for security checks"""
        # Rate limiting
        if not self._check_rate_limit(request):
            logger.warning(f"Rate limit exceeded for IP: {self._get_client_ip(request)}")
            return HttpResponseForbidden("Rate limit exceeded")
        
        # IP whitelist/blacklist check
        if not self._check_ip_access(request):
            logger.warning(f"IP access denied: {self._get_client_ip(request)}")
            return HttpResponseForbidden("Access denied")
        
        # Request size check
        if not self._check_request_size(request):
            logger.warning(f"Request too large from IP: {self._get_client_ip(request)}")
            return HttpResponseForbidden("Request too large")
        
        # Log suspicious activity
        self._log_suspicious_activity(request)
        
        return None
    
    def process_response(self, request, response):
        """Process outgoing responses for security headers"""
        # Add security headers
        response = self._add_security_headers(response)
        
        # Log response
        self._log_response(request, response)
        
        return response
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def _check_rate_limit(self, request):
        """Check rate limiting"""
        ip = self._get_client_ip(request)
        cache_key = f"rate_limit_{ip}"
        
        # Get current count
        current_count = cache.get(cache_key, 0)
        
        # Check if limit exceeded
        if current_count >= getattr(settings, 'RATE_LIMIT_REQUESTS', 100):
            return False
        
        # Increment counter
        cache.set(cache_key, current_count + 1, getattr(settings, 'RATE_LIMIT_WINDOW', 3600))
        
        return True
    
    def _check_ip_access(self, request):
        """Check IP access permissions"""
        ip = self._get_client_ip(request)
        
        # Check blacklist
        blacklisted_ips = getattr(settings, 'BLACKLISTED_IPS', [])
        for blacklisted_ip in blacklisted_ips:
            if ipaddress.ip_address(ip) in ipaddress.ip_network(blacklisted_ip):
                return False
        
        # Check whitelist (if enabled)
        whitelisted_ips = getattr(settings, 'WHITELISTED_IPS', [])
        if whitelisted_ips:
            for whitelisted_ip in whitelisted_ips:
                if ipaddress.ip_address(ip) in ipaddress.ip_network(whitelisted_ip):
                    return True
            return False
        
        return True
    
    def _check_request_size(self, request):
        """Check request size"""
        content_length = request.META.get('CONTENT_LENGTH', 0)
        max_size = getattr(settings, 'MAX_REQUEST_SIZE', 10 * 1024 * 1024)  # 10MB
        
        try:
            content_length = int(content_length)
            return content_length <= max_size
        except (ValueError, TypeError):
            return True
    
    def _log_suspicious_activity(self, request):
        """Log suspicious activity patterns"""
        ip = self._get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Check for suspicious patterns
        suspicious_patterns = [
            'sqlmap',
            'nikto',
            'nmap',
            'masscan',
            'zap',
            'burp',
            'w3af',
            'acunetix',
            'nessus',
            'openvas',
        ]
        
        user_agent_lower = user_agent.lower()
        for pattern in suspicious_patterns:
            if pattern in user_agent_lower:
                logger.warning(f"Suspicious user agent detected: {user_agent} from IP: {ip}")
                break
        
        # Check for SQL injection patterns
        query_string = request.META.get('QUERY_STRING', '')
        sql_patterns = [
            'union select',
            'drop table',
            'delete from',
            'insert into',
            'update set',
            'exec(',
            'execute(',
            'sp_',
            'xp_',
        ]
        
        query_string_lower = query_string.lower()
        for pattern in sql_patterns:
            if pattern in query_string_lower:
                logger.warning(f"Potential SQL injection attempt: {query_string} from IP: {ip}")
                break
    
    def _add_security_headers(self, response):
        """Add security headers to response"""
        # Content Security Policy
        response['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "img-src 'self' data: https:; "
            "font-src 'self' https://cdnjs.cloudflare.com; "
            "connect-src 'self'; "
            "frame-ancestors 'none';"
        )
        
        # X-Frame-Options
        response['X-Frame-Options'] = 'DENY'
        
        # X-Content-Type-Options
        response['X-Content-Type-Options'] = 'nosniff'
        
        # X-XSS-Protection
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Referrer Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Permissions Policy
        response['Permissions-Policy'] = (
            "geolocation=(), "
            "microphone=(), "
            "camera=(), "
            "payment=(), "
            "usb=(), "
            "magnetometer=(), "
            "gyroscope=(), "
            "speaker=()"
        )
        
        # Strict-Transport-Security (only in production)
        if not settings.DEBUG:
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
        
        return response
    
    def _log_response(self, request, response):
        """Log response information"""
        ip = self._get_client_ip(request)
        method = request.method
        path = request.path
        status_code = response.status_code
        
        # Log only important events
        if status_code >= 400:
            logger.warning(f"HTTP {status_code} for {method} {path} from IP: {ip}")
        elif status_code >= 300:
            logger.info(f"HTTP {status_code} for {method} {path} from IP: {ip}")


class AuditMiddleware(MiddlewareMixin):
    """Middleware for audit logging"""
    
    def process_request(self, request):
        """Log request information"""
        if request.user.is_authenticated:
            logger.info(f"User {request.user.username} accessed {request.path} via {request.method}")
    
    def process_response(self, request, response):
        """Log response information"""
        if request.user.is_authenticated and response.status_code >= 400:
            logger.warning(f"User {request.user.username} received HTTP {response.status_code} for {request.path}")
        
        return response


class DataIntegrityMiddleware(MiddlewareMixin):
    """Middleware for data integrity checks"""
    
    def process_request(self, request):
        """Check data integrity on requests"""
        if request.method in ['POST', 'PUT', 'PATCH']:
            self._validate_request_data(request)
    
    def _validate_request_data(self, request):
        """Validate request data for integrity"""
        # Check for potential data tampering
        if hasattr(request, 'POST'):
            for key, value in request.POST.items():
                if isinstance(value, str) and len(value) > 10000:
                    logger.warning(f"Large data field detected: {key} from IP: {self._get_client_ip(request)}")
        
        # Check for suspicious file uploads
        if hasattr(request, 'FILES'):
            for file in request.FILES.values():
                if file.size > 10 * 1024 * 1024:  # 10MB
                    logger.warning(f"Large file upload detected: {file.name} from IP: {self._get_client_ip(request)}")
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
