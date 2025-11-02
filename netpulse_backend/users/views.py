from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import IntegrityError
from .models import ContactMessage
import json

@api_view(['GET'])
@permission_classes([AllowAny])
def test_endpoint(request):
    """Simple test endpoint to verify API is working"""
    return Response({
        'success': True,
        'message': 'API is working correctly',
        'timestamp': '2024-08-22'
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    """Refresh JWT access token using refresh token"""
    try:
        data = json.loads(request.body)
        refresh_token = data.get('refresh')
        
        if not refresh_token:
            return Response({
                'success': False,
                'message': 'Refresh token is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Verify and decode the refresh token
            refresh = RefreshToken(refresh_token)
            user = User.objects.get(id=refresh['user_id'])
            
            # Generate new access token
            new_access_token = refresh.access_token
            
            return Response({
                'success': True,
                'access': str(new_access_token),
                'user': {
                    'id': user.id,
                    'name': user.first_name,
                    'email': user.email
                }
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'success': False,
                'message': 'Invalid or expired refresh token'
            }, status=status.HTTP_401_UNAUTHORIZED)
            
    except json.JSONDecodeError:
        return Response({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    try:
        # Debug: Print request data
        print(f"Request method: {request.method}")
        print(f"Request headers: {dict(request.headers)}")
        print(f"Request body: {request.body}")
        
        # Try to parse JSON data
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            # Try to get data from request.data (Django REST Framework)
            data = request.data
            print(f"Using request.data: {data}")
        
        # If still no data, try to get from POST
        if not data:
            data = request.POST
            print(f"Using request.POST: {data}")
        
        name = data.get('name')
        email = data.get('email')
        contact_no = data.get('contactNo')  # Get contact number from frontend
        password = data.get('password')
        
        print(f"Parsed data - name: {name}, email: {email}, contact_no: {contact_no}, password: {'*' * len(password) if password else 'None'}")

        if not all([name, email, contact_no, password]):
            print("Missing required fields")
            return Response({
                'success': False,
                'message': 'All fields are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        if len(password) < 6:
            print("Password too short")
            return Response({
                'success': False,
                'message': 'Password must be at least 6 characters'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Check if user already exists
        if User.objects.filter(email=email).exists():
            print("User already exists")
            return Response({
                'success': False,
                'message': 'An account with this email already exists. Please try logging in instead.',
                'error_type': 'duplicate_email'
            }, status=status.HTTP_400_BAD_REQUEST)

        print("Creating user...")
        # Create user
        try:
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=name
            )
            print(f"User created successfully: {user.id}")
            
            # Create UserProfile for the new user
            print("Creating UserProfile...")
            try:
                from .models import UserProfile
                print(f"About to create UserProfile with phone: {contact_no}")
                user_profile = UserProfile.objects.create(
                    user=user,
                    bio=f"Welcome {name}! This is your profile created on registration.",
                    phone=contact_no  # Store contact number in UserProfile
                )
                print(f"UserProfile created successfully: {user_profile.id}")
                print(f"UserProfile phone field: {user_profile.phone}")
                
                # Verify the profile was created correctly
                profile_check = UserProfile.objects.get(user=user)
                print(f"Profile verification - phone: {profile_check.phone}")
                
            except Exception as profile_error:
                print(f"UserProfile creation error: {profile_error}")
                import traceback
                traceback.print_exc()
                # Don't fail registration if profile creation fails
                print("Continuing with registration despite profile creation failure")
                
        except Exception as user_error:
            print(f"User creation error: {user_error}")
            import traceback
            traceback.print_exc()
            return Response({
                'success': False,
                'message': f'Failed to create user: {str(user_error)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        print("Generating JWT tokens...")
        # Generate JWT tokens
        try:
            refresh = RefreshToken.for_user(user)
            access_token = refresh.access_token
            print(f"Tokens generated successfully")
        except Exception as token_error:
            print(f"Token generation error: {token_error}")
            import traceback
            traceback.print_exc()
            return Response({
                'success': False,
                'message': f'Failed to generate tokens: {str(token_error)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        print("Sending success response...")
        return Response({
            'success': True,
            'message': 'User created successfully',
            'user': {
                'id': user.id,
                'name': user.first_name,
                'email': user.email
            },
            'access': str(access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        print(f"Registration error: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    try:
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')

        if not all([email, password]):
            return Response({
                'success': False,
                'message': 'Email and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Authenticate user
        user = authenticate(username=email, password=password)
        
        if user is None:
            return Response({
                'success': False,
                'message': 'Invalid email or password'
            }, status=status.HTTP_401_UNAUTHORIZED)

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token

        return Response({
            'success': True,
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'name': user.first_name,
                'email': user.email
            },
            'access': str(access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_200_OK)

    except json.JSONDecodeError:
        return Response({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def logout(request):
    """Logout user and blacklist refresh token"""
    try:
        data = json.loads(request.body)
        refresh_token = data.get('refresh')
        
        if refresh_token:
            try:
                # Blacklist the refresh token
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                # Token might already be invalid, continue with logout
                pass
        
        return Response({
            'success': True,
            'message': 'Logout successful'
        }, status=status.HTTP_200_OK)
        
    except json.JSONDecodeError:
        return Response({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def get_user_profile(request):
    try:
        user = request.user
        return Response({
            'success': True,
            'user': {
                'id': user.id,
                'name': user.first_name,
                'email': user.email
            }
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def contact(request):
    try:
        print("=== CONTACT VIEW CALLED ===")
        print(f"Request method: {request.method}")
        print(f"Request headers: {dict(request.headers)}")
        print(f"Request body: {request.body}")
        
        data = json.loads(request.body)
        name = data.get('name')
        email = data.get('email')
        subject = data.get('subject')
        message = data.get('message')
        
        print(f"Parsed data - name: {name}, email: {email}, subject: {subject}, message: {message}")

        if not all([name, email, subject, message]):
            print("Missing required fields")
            return Response({'success': False, 'message': 'All fields are required'}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user if request.user and request.user.is_authenticated else None
        print(f"User: {user}")
        
        print("Creating ContactMessage...")
        contact_msg = ContactMessage.objects.create(
            user=user,
            name=name,
            email=email,
            subject=subject,
            messages=message,  # Populate the new messages field
            message=message
        )
        print(f"ContactMessage created successfully with ID: {contact_msg.id}")

        return Response({'success': True, 'message': 'Message received'}, status=status.HTTP_201_CREATED)
    except json.JSONDecodeError as e:
        print(f"JSON decode error: {e}")
        return Response({'success': False, 'message': 'Invalid JSON data'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        print(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return Response({'success': False, 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
