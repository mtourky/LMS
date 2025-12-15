from django.utils import timezone
from django.conf import settings
from django.db.models import Q
import jwt
import ipaddress
from datetime import datetime, timedelta
import logging
import hashlib
import uuid
from ..models import UserDevice, ContentView


logger = logging.getLogger(__name__)

class SecurityMixin:
    """Mixin for security checks and logging"""
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def get_user_agent(self, request):
        return request.META.get('HTTP_USER_AGENT', '')

    def check_device_authorization(self, request):
        """Check if the current device is authorized for this user"""
        user = request.user
        if not user.is_authenticated:
            return False
        device_uuid = request.COOKIES.get('device_id')
        if not device_uuid:
            return False
        try:
            device = UserDevice.objects.get(user=user, device_uuid=device_uuid)
            device.last_active = timezone.now()
            device.save()
            return device.is_trusted
        except UserDevice.DoesNotExist:
            return False

    def check_geo_restrictions(self, request, security_policy):
        if not security_policy.geo_restriction_enabled:
            return True
        return True

    def check_ip_restrictions(self, request, security_policy):
        if not security_policy.ip_restriction_enabled:
            return True
        client_ip = self.get_client_ip(request)
        if not client_ip:
            return False
        allowed_ips = security_policy.allowed_ips
        if not allowed_ips:
            return True
        client_ip_obj = ipaddress.ip_address(client_ip)
        for ip_range in allowed_ips.split(','):
            try:
                if '/' in ip_range:
                    network = ipaddress.ip_network(ip_range.strip(), strict=False)
                    if client_ip_obj in network:
                        return True
                else:
                    if client_ip_obj == ipaddress.ip_address(ip_range.strip()):
                        return True
            except ValueError:
                continue
        return False

    def generate_content_token(self, user, content, expiry_minutes=30):
        payload = {
            'user_id': str(user.id),
            'content_id': str(content.id),
            'exp': datetime.now(timezone.utc) + timedelta(minutes=expiry_minutes),
            'jti': str(uuid.uuid4())
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        return token

    def verify_content_token(self, token, content_id):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            if str(payload['content_id']) != str(content_id):
                return False
            return True
        except jwt.ExpiredSignatureError:
            return False
        except jwt.InvalidTokenError:
            return False

    def log_content_view(self, user, content, request, token=None):
        ContentView.objects.create(
            student=user,
            content=content,
            ip_address=self.get_client_ip(request),
            user_agent=self.get_user_agent(request),
            device_info=request.COOKIES.get('device_id', ''),
            content_access_token=token
        )
