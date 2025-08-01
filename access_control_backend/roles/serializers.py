from rest_framework import serializers
from django.contrib.auth.models import Permission
from .models import Role

class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename', 'content_type']

class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    group_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    users_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'description', 'created_at', 'updated_at',
            'permissions', 'permission_ids', 'group_ids', 'users_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_users_count(self, obj):
        return obj.users.count()
    
    def create(self, validated_data):
        permission_ids = validated_data.pop('permission_ids', [])
        group_ids = validated_data.pop('group_ids', [])
        
        role = Role.objects.create(**validated_data)
        
        if permission_ids:
            role.permissions.set(permission_ids)
        if group_ids:
            role.groups.set(group_ids)
        
        return role
    
    def update(self, instance, validated_data):
        permission_ids = validated_data.pop('permission_ids', None)
        group_ids = validated_data.pop('group_ids', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        
        if permission_ids is not None:
            instance.permissions.set(permission_ids)
        if group_ids is not None:
            instance.groups.set(group_ids)
        
        return instance