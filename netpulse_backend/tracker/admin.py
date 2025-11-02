
from django.contrib import admin
from .models import Keyword, Mention, SentimentAnalysis

# This "registers" your models with the admin site
admin.site.register(Keyword)
admin.site.register(Mention)
admin.site.register(SentimentAnalysis)