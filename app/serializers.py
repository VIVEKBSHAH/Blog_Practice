from rest_framework import serializers
from app.models import Article,User
# from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate

class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model=Article
        fields='__all__'
# class UserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model=User
#         fields='__all__'
#     def create(self,validated_data):
#         password=validated_data.get('password')
#         if password:
#             validated_data['password']=make_password(password)
#         user=User.objects.create(**validated_data)
#         return user
#     def update(self,instance,validated_data):
#         password=validated_data.get('password',None)
#         if password:
#             validated_data['password']=make_password(password)
#         instance.name=validated_data.get('name',instance.name)
#         instance.email=validated_data.get('email',instance.email)
#         instance.password=validated_data.get('password',instance.password)
#         instance.save()
#         return instance

class UserRegistrationSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True)
    class Meta:
        model=User
        fields='__all__'
        extra_kwargs={'password':{'write_only':True}}
    def create(self,validated_data):
        validated_data['password']=make_password(validated_data['password'])
        user=User.objects.create(**validated_data)
        return user
    def validate_email(self,value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value

class UserLoginSerializer(serializers.Serializer):
    email=serializers.EmailField()
    password=serializers.CharField(write_only=True)
    def validate(self,attrs):
        email=attrs.get('email')
        password=attrs.get('password')
        if email and password:
            user=authenticate(email=email,password=password)
            if not user:
                raise serializers.ValidationError("Invalid email or password")
        else:
            raise serializers.ValidationError("Both email and password are required")
        attrs['user']=user
        return attrs

class UserLogoutSerializer(serializers.Serializer):
    refresh=serializers
    def validate(self,attrs):
        self.token=attrs['refresh']
        return attrs