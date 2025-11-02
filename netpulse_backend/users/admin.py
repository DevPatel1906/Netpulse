from django.contrib import admin
from .models import ContactMessage, UserProfile


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
	list_display = ("id", "name", "email", "subject", "messages", "created_at")
	search_fields = ("name", "email", "subject", "messages", "message")
	list_filter = ("created_at",)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
	list_display = ("get_user_name", "get_user_email", "phone", "created_at")
	search_fields = ("user__username", "user__email", "phone")
	list_filter = ("created_at",)
	
	def get_user_name(self, obj):
		return obj.user.first_name or obj.user.username
	get_user_name.short_description = "Name"
	
	def get_user_email(self, obj):
		return obj.user.email
	get_user_email.short_description = "Email"
