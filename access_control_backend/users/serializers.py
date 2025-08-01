from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    roles = serializers.StringRelatedField(many=True, read_only=True)
    role_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'name', 'password', 'status', 'is_active',
            'last_login', 'created_at', 'updated_at', 'roles', 'role_ids'
        ]
        read_only_fields = ['id', 'last_login', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        role_ids = validated_data.pop('role_ids', [])
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        
        if role_ids:
            user.roles.set(role_ids)
        
        return user
    
    def update(self, instance, validated_data):
        role_ids = validated_data.pop('role_ids', None)
        password = validated_data.pop('password', None)
        
        if password:
            instance.set_password(password)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        
        if role_ids is not None:
            instance.roles.set(role_ids)
        
        return instance

class UserListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views."""
    roles_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'status', 'roles_count', 'created_at']
    
    def get_roles_count(self, obj):
        return obj.roles.count()