from rest_framework import serializers
from .models import Group

class GroupSerializer(serializers.ModelSerializer):
    application_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    applications = serializers.StringRelatedField(many=True, read_only=True)
    roles_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Group
        fields = [
            'id', 'name', 'description', 'created_at', 'updated_at',
            'applications', 'application_ids', 'roles_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_roles_count(self, obj):
        return obj.roles.count()
    
    def create(self, validated_data):
        application_ids = validated_data.pop('application_ids', [])
        group = Group.objects.create(**validated_data)
        
        if application_ids:
            group.applications.set(application_ids)
        
        return group
    
    def update(self, instance, validated_data):
        application_ids = validated_data.pop('application_ids', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        
        if application_ids is not None:
            instance.applications.set(application_ids)
        
        return instance