from rest_framework import serializers
from ..models import Document

class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = [
            'id', 'content', 'file', 'file_type', 'encrypted_version'
        ]
