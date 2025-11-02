from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

class Command(BaseCommand):
    help = 'Test the authentication system'

    def handle(self, *args, **options):
        self.stdout.write('Testing authentication system...')
        
        try:
            # Test user creation
            test_user, created = User.objects.get_or_create(
                username='test@example.com',
                defaults={
                    'email': 'test@example.com',
                    'first_name': 'Test',
                    'is_active': True
                }
            )
            
            if created:
                test_user.set_password('testpass123')
                test_user.save()
                self.stdout.write(self.style.SUCCESS('Test user created successfully'))
            else:
                self.stdout.write('Test user already exists')
            
            # Test token generation
            refresh = RefreshToken.for_user(test_user)
            access_token = refresh.access_token
            
            self.stdout.write(self.style.SUCCESS('JWT tokens generated successfully'))
            self.stdout.write(f'Access token: {str(access_token)[:50]}...')
            self.stdout.write(f'Refresh token: {str(refresh)[:50]}...')
            
            # Test token validation
            try:
                user_id = access_token['user_id']
                user = User.objects.get(id=user_id)
                self.stdout.write(self.style.SUCCESS(f'Token validation successful for user: {user.email}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Token validation failed: {e}'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Authentication test failed: {e}'))
            import traceback
            traceback.print_exc()


