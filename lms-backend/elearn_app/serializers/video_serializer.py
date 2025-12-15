from rest_framework import serializers
from ..models import Video

class VideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = [
            'id', 'content', 'file', 'external_url', 'hls_url',
            'dash_url', 'thumbnail', 'transcript', 'encoding_status'
        ]
