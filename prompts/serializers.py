from rest_framework import serializers
from .models import Prompt
from django.contrib.auth.models import User


class PromptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prompt
        fields = [
            'id',
            'prompt_text',
            'response_text',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'response_text', 'created_at', 'updated_at']

    def validate_prompt_text(self, value: str) -> str:
        if not value or not value.strip():
            raise serializers.ValidationError('prompt_text cannot be empty')
        if len(value) > 8192:
            raise serializers.ValidationError('prompt_text too long (max 8192 chars)')
        return value


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
        )
        return user
