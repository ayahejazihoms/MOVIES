from rest_framework import serializers
from django.contrib.auth import get_user_model
import re

User = get_user_model()

class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    birthday = serializers.DateField()
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate_password(self, value):
        if len(value) < 8 or not re.search(r'[A-Z]', value) or not re.search(r'[a-z]', value) or not re.search(r'[#!%&@^$*]', value):
            raise serializers.ValidationError("كلمة المرور ضعيفة")
        return value

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("كلمتا المرور غير متطابقتين")
        return data

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            birth_date=validated_data['birthday']
        )
        return user

from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model

User = get_user_model()

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(email=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError("بيانات الدخول غير صحيحة")
        data['user'] = user
        return data

from rest_framework import serializers
from mov.models import Profile,Movie

from rest_framework import serializers
from .models import Profile

from rest_framework import serializers
from .models import Profile

from rest_framework import serializers
from .models import Profile,Genre

class ProfileCreateSerializer(serializers.ModelSerializer):
    class Meta:
        profile_image = serializers.ImageField(required=False)
        model = Profile
        exclude = ['user', 'pin_code']
class PinCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['pin_code']
class ProfileInterestSerializer(serializers.ModelSerializer):
    interests = serializers.PrimaryKeyRelatedField(queryset=Genre.objects.all(), many=True)

    class Meta:
        model = Profile
        fields = ['interests']
        
from rest_framework import serializers
from .models import Genre

class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['name']
        


class MovieSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True)
    views_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Movie
        fields = ['id', 'title', 'poster_url', 'release_year', 'category', 'genres', 'views_count']

class MoviieSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True)

    class Meta:
        model = Movie
        fields = [
            'id',
            'title',
            'genres'
            
            'release_year',
            
            
            'poster_url',
            'video_url',
           
           
        ]        
        
class ExploreMovieSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True)

    class Meta:
        model = Movie
        fields = ['title', 'poster_url', 'genres']

class MyListMovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['title', 'poster_url']                
        