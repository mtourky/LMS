from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from ..models import User, UserDevice
from ..serializers import UserSerializer
import secrets
import uuid

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]  # Default permission
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.role == 'admin':
            return User.objects.all()
        return User.objects.filter(id=user.id)
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action == 'create':
            # Allow anyone to register (create a new user)
            permission_classes = [AllowAny]
        elif self.action == 'list':
            # Only admins can list all users
            permission_classes = [IsAdminUser]
        else:
            # All other actions require authentication
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
    
    def create(self, request, *args, **kwargs):
        """
        Create a new user (registration)
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Remove role from validated_data if user is not admin
        # Since this is registration, user won't be authenticated
        validated_data = serializer.validated_data
        if 'role' in validated_data:
            # Remove role field for public registration
            validated_data.pop('role', None)
        
        user = serializer.save()
        headers = self.get_success_headers(serializer.data)
        return Response(
            {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'date_joined': user.date_joined
            }, 
            status=status.HTTP_201_CREATED, 
            headers=headers
        )
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def enable_mfa(self, request, pk=None):
        if str(request.user.id) != pk and not request.user.is_staff:
            return Response({"detail": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)
        
        user = self.get_object()
        user.mfa_secret = secrets.token_hex(16)
        user.mfa_enabled = True
        user.save()
        return Response({"detail": "MFA enabled successfully"})
    
    @action(detail=False, methods=['post'])
    def register_device(self, request):
        user = request.user
        device_uuid = request.data.get('device_uuid')
        device_name = request.data.get('device_name', 'Unknown Device')
        device_type = request.data.get('device_type', 'other')
        
        if not device_uuid:
            return Response({"detail": "Device UUID is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        devices_count = UserDevice.objects.filter(user=user).count()
        max_devices = 2
        if devices_count >= max_devices:
            return Response({"detail": f"Maximum number of devices ({max_devices}) reached."}, status=status.HTTP_400_BAD_REQUEST)
        
        device, created = UserDevice.objects.get_or_create(
            user=user,
            device_uuid=device_uuid,
            defaults={
                'device_name': device_name,
                'device_type': device_type,
                'os_info': request.data.get('os_info'),
                'browser_info': request.data.get('browser_info'),
                'is_trusted': False
            }
        )
        
        if not created:
            device.device_name = device_name
            device.device_type = device_type
            device.os_info = request.data.get('os_info')
            device.browser_info = request.data.get('browser_info')
            device.save()
        
        return Response({
            "detail": "Device registered successfully",
            "device_id": device.id,
            "trusted": device.is_trusted
        })
    
    @action(detail=False, methods=['get'])
    def devices(self, request):
        user = request.user
        devices = UserDevice.objects.filter(user=user)
        return Response({
            "devices": [
                {
                    "id": device.id,
                    "name": device.device_name,
                    "type": device.device_type,
                    "trusted": device.is_trusted,
                    "last_active": device.last_active
                }
                for device in devices
            ]
        })