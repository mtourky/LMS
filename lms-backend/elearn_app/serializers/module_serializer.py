from rest_framework import serializers
from ..models import Module
from .content_serializer import ContentSerializer


class ModuleSerializer(serializers.ModelSerializer):
    content_count = serializers.SerializerMethodField()
    # contents = ContentSerializer(many=True, read_only=True) 

    class Meta:
        model = Module
        fields = [
            'id', 'course', 'title', 'description', 'order',
            'created_at', 'updated_at', 'content_count'
            # ,'contents'
        ]
    
    def get_content_count(self, obj):
        return obj.contents.count()
