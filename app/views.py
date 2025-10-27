from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import permissions
from app.models import Article,User
from app.serializers import ArticleSerializer,UserRegistrationSerializer,UserLoginSerializer,UserLogoutSerializer
from app.permissions import IsOwnerOrReadOnly
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate,login,logout,get_user_model
# Create your views here.
User=get_user_model()
class ArticleListAV(APIView):
    permission_classes=[permissions.IsAuthenticatedOrReadOnly]
    def get(self,request):
        articles=Article.objects.all()
        serializer=ArticleSerializer(articles,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    def post(self,request):
        serializer=ArticleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data,status=status.HTTP_201_CREATED)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
class ArticleDetailAV(APIView):
    permission_classes=[IsOwnerOrReadOnly]
    def get(self,request,pk):
        try:
            article=Article.objects.get(pk=pk)
        except Article.DoesNotExist:
            return Response({'error':'Article not found'},status=status.HTTP_404_NOT_FOUND)
        serializer=ArticleSerializer(article)
        return Response(serializer.data,status=status.HTTP_200_OK)
    def put(self,request,pk):
        try:
            article=Article.objects.get(pk=pk)
        except Article.DoesNotExist:
            return Response({'error':'Article not found'},status=status.HTTP_404_NOT_FOUND)
        serializer=ArticleSerializer(article,data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    def delete(self,request,pk):
        try:
            article=Article.objects.get(pk=pk)
        except Article.DoesNotExist:
            return Response({'error':'Article not found'},status=status.HTTP_404_NOT_FOUND)
        article.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    def patch(self,request,pk):
        try:
            article=Article.objects.get(pk=pk)
        except Article.DoesNotExist:
            return Response({'error':'Article not found'},status=status.HTTP_404_NOT_FOUND)
        serializer=ArticleSerializer(article,data=request.data,partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    
# class UserRegistrationView(APIView):
#     permission_classes=[permissions.AllowAny]
#     def post(self,request):
#         email=request.data.get('email')
#         password=request.data.get('password')
#         name=request.data.get('name')
        
#         if not email or not password or not name:
#             return Response({'error':'Please provide email, password and name'},status=status.HTTP_400_BAD_REQUEST)
        
#         if User.objects.filter(email=email).exists():
#             return Response({'error':'Email ID already exists'},status=400)
        
#         user=User.objects.create(email=email,password=password,name=name)
#         user.save() #User saved successfully
#         refresh=RefreshToken.for_user(user)
#         return Response({
#             'message':'User Registered Successfully',
#             'username':user.email,
#             'name':user.name,
#             'access':str(refresh.access),
#             'refresh':str(refresh)
#             },status=201)
        
class UserRegistrationView(APIView):
    permission_classes=[permissions.AllowAny]
    def post(self,request):
        serializer=UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user=serializer.save()
            refresh=RefreshToken.for_user(user)
            return Response({
            'message':'User Registered Successfully',
            'username':user.email,
            'name':user.name,
            'access':str(refresh.access),
            'refresh':str(refresh)
            },status=201)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
class UserLoginView(APIView):
    permission_classes=[permissions.AllowAny]  
    def post(self,request):
        serializer=UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            # return Response(serializer.validated_data,status=status.HTTP_200_OK)
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            return Response({
            'email': user.email,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    
# class UserLogoutView(APIView):
#     permission_classes=[permissions.IsAuthenticated]
#     def post(self,request):
#         try:
#             refresh_token=request.data.get('refresh')
#             if not refresh_token:
#                 return Response({'error':'Refresh token is required'},status=status.HTTP_400_BAD_REQUEST)
#             token=RefreshToken(refresh_token)
#             token.blacklist()
#             logout(request)
#             return Response({'message':'Logout Successful'},status=status.HTTP_200_OK)
#         except Exception as e:
#             return Response({'error':'Invalid token or token expired'},status=status.HTTP_400_BAD_REQUEST)

class UserLogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = UserLogoutSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()  # blacklists the refresh token
            return Response({"detail": "Successfully logged out"}, status=status.HTTP_204_NO_CONTENT)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)