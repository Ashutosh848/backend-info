from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from utils.permissions import RoleBasedPermission
from utils.mixins import BulkActionMixin, StatusToggleMixin
from .models import User
from .serializers import UserSerializer, UserListSerializer
from .filters import UserFilter

class UserViewSet(BulkActionMixin, StatusToggleMixin, viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [RoleBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = UserFilter
    search_fields = ['email', 'name']
    ordering_fields = ['created_at', 'name', 'email']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return UserListSerializer
        return UserSerializer
    
    @action(detail=True, methods=['post'])
    def assign_roles(self, request, pk=None):
        """Assign roles to user."""
        user = self.get_object()
        role_ids = request.data.get('role_ids', [])
        
        user.roles.set(role_ids)
        return Response({'message': 'Roles assigned successfully'})
    
    @action(detail=True, methods=['get'])
    def permissions(self, request, pk=None):
        """Get user permissions through roles."""
        user = self.get_object()
        permissions = []
        
        for role in user.roles.all():
            for permission in role.permissions.all():
                permissions.append({
                    'id': permission.id,
                    'name': permission.name,
                    'codename': permission.codename,
                    'role': role.name
                })
        
        return Response({'permissions': permissions})
    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        user.delete()
        return Response({'message': 'User deleted successfully'}, status=status.HTTP_200_OK)