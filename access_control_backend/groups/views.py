from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from utils.permissions import RoleBasedPermission
from utils.mixins import BulkActionMixin
from .models import Group
from .serializers import GroupSerializer
from .filters import GroupFilter

class GroupViewSet(BulkActionMixin, viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [RoleBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = GroupFilter
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['get'])
    def roles(self, request, pk=None):
        """Get roles that belong to this group."""
        group = self.get_object()
        roles = group.roles.all()
        from roles.serializers import RoleSerializer
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)