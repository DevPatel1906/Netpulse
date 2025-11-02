# tracker/serializers.py
from rest_framework import serializers
from .models import Mention, Keyword, SentimentAnalysis, Topic, MentionTopic

class KeywordSerializer(serializers.ModelSerializer):
    class Meta:
        model = Keyword
        fields = ['id', 'name', 'created_at']

class SentimentAnalysisSerializer(serializers.ModelSerializer):
    mention_content = serializers.CharField(source='mention.content', read_only=True)
    mention_source = serializers.CharField(source='mention.source', read_only=True)
    mention_published_at = serializers.DateTimeField(source='mention.published_at', read_only=True)
    
    class Meta:
        model = SentimentAnalysis
        fields = [
            'id', 'sentiment_label', 'sentiment_score', 'emotion_label', 
            'urgency_score', 'mention_content', 'mention_source', 'mention_published_at'
        ]

class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = ['id', 'name', 'created_at']

class MentionTopicSerializer(serializers.ModelSerializer):
    topic = TopicSerializer(read_only=True)
    
    class Meta:
        model = MentionTopic
        fields = ['id', 'topic', 'relevance_score']

class MentionSerializer(serializers.ModelSerializer):
    keyword = KeywordSerializer(read_only=True)
    sentiment = SentimentAnalysisSerializer(read_only=True)
    topics = MentionTopicSerializer(source='mentiontopic_set', many=True, read_only=True)
    
    class Meta:
        model = Mention
        fields = [
            'id', 'keyword', 'content', 'url', 'source', 'author', 
            'published_at', 'scraped_at', 'sentiment', 'topics'
        ]