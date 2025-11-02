# tracker/models.py
from django.db import models

class Keyword(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Mention(models.Model):
    SOURCE_CHOICES = [
        ('reddit', 'Reddit'),
        ('news_api', 'News API'),
        ('rss_feed', 'RSS'),
    ]

    keyword = models.ForeignKey(Keyword, on_delete=models.CASCADE, related_name='mentions')
    content = models.TextField()
    url = models.URLField(max_length=1024, unique=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    author = models.CharField(max_length=255, blank=True, null=True)
    published_at = models.DateTimeField()
    scraped_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        # Using simple string joining
        return self.keyword.name + " - " + self.content[:50]


class SentimentAnalysis(models.Model):
    mention = models.OneToOneField(Mention, on_delete=models.CASCADE, related_name='sentiment')
    sentiment_label = models.CharField(max_length=20)
    sentiment_score = models.FloatField()
    emotion_label = models.CharField(max_length=20, blank=True, null=True) # Add this new field
    urgency_score = models.FloatField(default=0.0)

    def __str__(self):
        # Using simple string joining
        return self.sentiment_label + " (" + str(self.sentiment_score) + ") for mention ID " + str(self.mention.id)

# ... (your existing Keyword, Mention, and SentimentAnalysis models are here) ...

class Topic(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class MentionTopic(models.Model):
    mention = models.ForeignKey(Mention, on_delete=models.CASCADE, related_name='topics')
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='mentions')
    relevance_score = models.FloatField(default=0.0)

    class Meta:
        # Ensure a mention is only linked to a topic once
        unique_together = ('mention', 'topic')

    def __str__(self):
        return self.topic.name + " in mention " + str(self.mention.id)