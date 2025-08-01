from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.contrib.auth.models import Permission
from utils.permissions import RoleBasedPermission
from utils.mixins import BulkActionMixin
from .models import Role
from .serializers import RoleSerializer, PermissionSerializer
from .filters import RoleFilter

class RoleViewSet(BulkActionMixin, viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [RoleBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = RoleFilter
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def available_permissions(self, request):
        """Get all available permissions."""
        permissions = Permission.objects.all()
        serializer = PermissionSerializer(permissions, many=True)
        print("akjdkasdkadjkasd")
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def users(self, request, pk=None):
        """Get users assigned to this role."""
        role = self.get_object()
        users = role.users.all()
        from users.serializers import UserListSerializer
        serializer = UserListSerializer(users, many=True)
        return Response(serializer.data)