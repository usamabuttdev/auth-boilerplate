from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from apps.users.models import UserRole

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Public self-registration serializer for members.
    Enforces password validation and sets role to MEMBER by default.
    """
    password = serializers.CharField(
        write_only=True, 
        required=True, 
        validators=[validate_password]
    )
    
    class Meta:
        model = User
        fields = ('email', 'password', 'first_name', 'last_name')
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
        }

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            role=UserRole.MEMBER  # Explicitly force MEMBER role
        )
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for standard members to view and update their profile.
    Email and role fields are read-only to prevent unauthorized updates.
    """
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'role', 'date_joined')
        read_only_fields = ('id', 'email', 'role', 'date_joined')


class UserAdminSerializer(serializers.ModelSerializer):
    """
    Full privilege serializer for Admin CRUD operations.
    Allows managing roles, active states, and staff assignments.
    """
    password = serializers.CharField(
        write_only=True, 
        required=False, 
        validators=[validate_password]
    )

    class Meta:
        model = User
        fields = ('id', 'email', 'password', 'first_name', 'last_name', 'role', 'is_active', 'is_staff', 'date_joined')
        read_only_fields = ('id', 'date_joined')

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        role = validated_data.get('role', UserRole.MEMBER)
        
        # Ensure staff status aligns with the admin role choice
        if role == UserRole.ADMIN:
            validated_data['is_staff'] = True
            
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            # Set unusable password if none was specified during admin creation
            user.set_unusable_password()
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        
        # Aligns staff status with role updates
        if 'role' in validated_data:
            role = validated_data['role']
            if role == UserRole.ADMIN:
                instance.is_staff = True
            elif role == UserRole.MEMBER and not instance.is_superuser:
                # Do not demote superusers from staff
                instance.is_staff = False
                
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
            
        if password:
            instance.set_password(password)
            
        instance.save()
        return instance
