from rest_framework import serializers
from ..models import SecurityPolicy

class SecurityPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityPolicy
        fields = [
            'id', 'name', 'description', 'is_global', 'courses',
            'max_devices_per_user', 'max_views_per_content',
            'access_token_expiry', 'geo_restriction_enabled',
            'allowed_countries', 'ip_restriction_enabled',
            'allowed_ips', 'prevent_screen_capture',
            'prevent_right_click', 'prevent_dev_tools',
            'watermark_text', 'drm_level'
        ]
