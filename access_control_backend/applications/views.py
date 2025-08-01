from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from utils.permissions import RoleBasedPermission
from utils.mixins import BulkActionMixin, StatusToggleMixin
from .models import Application
from .serializers import ApplicationSerializer
from .filters import ApplicationFilter

class ApplicationViewSet(BulkActionMixin, StatusToggleMixin, viewsets.ModelViewSet):
    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    permission_classes = [RoleBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ApplicationFilter
    search_fields = ['name', 'description', 'url']
    ordering_fields = ['created_at', 'name', 'status']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['get'])
    def groups(self, request, pk=None):
        """Get groups that have access to this application."""
        application = self.get_object()
        groups = application.groups.all()
        from groups.serializers import GroupSerializer
        serializer = GroupSerializer(groups, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def users_with_access(self, request, pk=None):
        """Get all users who have access to this application through their roles."""
        application = self.get_object()
        users = set()
        
        # Get all groups that have access to this application
        for group in application.groups.all():
            # Get all roles in these groups
            for role in group.roles.all():
                # Get all users with these roles
                users.update(role.users.all())
        
        from users.serializers import UserListSerializer
        serializer = UserListSerializer(list(users), many=True)
        return Response(serializer.data)