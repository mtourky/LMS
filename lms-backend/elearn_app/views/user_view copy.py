from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from ..models import User, UserDevice
from ..serializers import UserSerializer
import secrets
import uuid

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.role == 'admin':
            return User.objects.all()
        return User.objects.filter(id=user.id)

    def get_permissions(self):
        if self.action in ['create', 'list']:
            return [IsAdminUser()]
        return [IsAuthenticated()]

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
