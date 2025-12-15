from rest_framework import serializers
from django.contrib.auth import get_user_model
from ..models import User

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    role = serializers.CharField(required=False)

    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                  'role', 'date_joined', 'password']

    def validate_role(self, value):
        # Only validate role if we have a request context (authenticated user)
        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            user = request.user
            if not (user.is_staff or user.role == 'admin'):
                raise serializers.ValidationError("You are not allowed to set role.")
        else:
            # For registration (no authenticated user), don't allow role setting
            raise serializers.ValidationError("Role cannot be set during registration.")
        return value

    def validate_password(self, value):
        """
        Validate password strength
        """
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        return value

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        # Remove role from validated_data for public registration
        validated_data.pop('role', None)
        
        user = super().create(validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user