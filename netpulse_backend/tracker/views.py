from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view
from django.db.models import Count, Q, Avg
from django.utils import timezone
from datetime import timedelta
from .models import Mention, Keyword, SentimentAnalysis, Topic, MentionTopic
from .serializers import MentionSerializer, KeywordSerializer, SentimentAnalysisSerializer
from .tasks import fetch_mentions_for_keyword
import json
from datetime import datetime

# Create your views here.

class MentionListAPIView(generics.ListAPIView):
    serializer_class = MentionSerializer

    def get_queryset(self):
        qs = Mention.objects.all().order_by('-published_at')
        source = self.request.query_params.get('source')
        keyword = self.request.query_params.get('keyword')
        if source:
            qs = qs.filter(source=source)
        if keyword:
            qs = qs.filter(keyword__name__icontains=keyword)
        return qs


class MentionSourceCountsAPIView(APIView):
    def get(self, request):
        counts = (
            Mention.objects.values('source')
            .annotate(total=Count('id'))
            .order_by('-total')
        )
        return Response(list(counts))


class KeywordSearchAPIView(APIView):
    """Search or create keyword and fetch mentions"""
    
    def post(self, request):
        keyword_name = request.data.get('keyword', '').strip()
        
        if not keyword_name:
            return Response(
                {'error': 'Keyword is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get or create keyword
        keyword, created = Keyword.objects.get_or_create(name=keyword_name.lower())
        
        # Trigger Celery task to fetch mentions
        fetch_mentions_for_keyword.delay(keyword.id, keyword_name)
        
        return Response({
            'message': f'Searching for mentions of "{keyword_name}"',
            'keyword_id': keyword.id,
            'created': created
        }, status=status.HTTP_200_OK)


class SentimentAnalysisAPIView(APIView):
    """Get sentiment analysis data for dashboard"""
    
    def get(self, request):
        keyword = request.query_params.get('keyword', '')
        time_range = request.query_params.get('time_range', '7d')  # Changed from '24h' to '7d' to show more data
        
        # Calculate time range
        now = timezone.now()
        if time_range == '24h':
            start_time = now - timedelta(hours=24)
        elif time_range == '7d':
            start_time = now - timedelta(days=7)
        elif time_range == '30d':
            start_time = now - timedelta(days=30)
        else:
            start_time = now - timedelta(hours=24)
        
        # If no keyword is provided, extend the time range to get more data
        if not keyword:
            start_time = now - timedelta(days=30)  # Default to 30 days for general data
        
        print(f"Time range: {time_range}, Start time: {start_time}, End time: {now}")
        
        # Filter mentions by time and keyword
        mentions_filter = Q(published_at__gte=start_time)
        if keyword:
            # First try exact match (case-insensitive), then try partial match
            # This ensures we get the most relevant keyword first
            exact_keywords = Keyword.objects.filter(name__iexact=keyword)
            if exact_keywords.exists():
                # Use exact match keywords
                mentions_filter &= Q(keyword__in=exact_keywords)
                print(f"Using exact match keywords: {[k.name for k in exact_keywords]}")
            else:
                # Fallback to partial match
                keyword_filter = Q(keyword__name__icontains=keyword)
                mentions_filter &= keyword_filter
                print(f"Using partial match for keyword: {keyword}")
        
        mentions = Mention.objects.filter(mentions_filter)
        
        # Debug logging
        print(f"Searching for keyword: '{keyword}'")
        print(f"Total mentions found: {mentions.count()}")
        
        # If no mentions found with time filtering, try without time filter for the specific keyword
        if mentions.count() == 0 and keyword:
            print("No mentions found with time filter, trying without time constraint...")
            # Get all keywords that match (case-insensitive)
            matching_keywords = Keyword.objects.filter(name__iexact=keyword)
            if matching_keywords.exists():
                mentions = Mention.objects.filter(keyword__in=matching_keywords)
                print(f"Mentions found without time filter: {mentions.count()}")
            else:
                # Fallback to partial match
                mentions = Mention.objects.filter(keyword__name__icontains=keyword)
                print(f"Mentions found with partial match: {mentions.count()}")
        
        # If still no mentions found, try to get any mentions for the keyword regardless of time
        if mentions.count() == 0 and keyword:
            print("Still no mentions found, trying to get any mentions for this keyword...")
            matching_keywords = Keyword.objects.filter(name__iexact=keyword)
            if matching_keywords.exists():
                mentions = Mention.objects.filter(keyword__in=matching_keywords)
                print(f"Found {mentions.count()} mentions without time filtering")
        
        if keyword:
            # Check what keywords exist in the database
            existing_keywords = Keyword.objects.filter(name__icontains=keyword)
            print(f"Keywords matching '{keyword}': {[k.name for k in existing_keywords]}")
            
            # Check mentions for these keywords
            for kw in existing_keywords:
                kw_mentions = Mention.objects.filter(keyword=kw)
                print(f"Keyword '{kw.name}' has {kw_mentions.count()} total mentions")
                if start_time:
                    time_filtered_mentions = kw_mentions.filter(published_at__gte=start_time)
                    print(f"Keyword '{kw.name}' has {time_filtered_mentions.count()} mentions in time range")
        
        # Get sentiment data
        sentiment_data = SentimentAnalysis.objects.filter(
            mention__in=mentions
        ).select_related('mention')
        
        print(f"Sentiment data found: {sentiment_data.count()}")
        
        # Aggregate sentiment data
        sentiment_counts = sentiment_data.values('sentiment_label').annotate(
            count=Count('id')
        )
        
        print(f"Sentiment counts: {list(sentiment_counts)}")
        
        # Simplified time grouping using Python instead of complex SQL
        if time_range == '24h':
            # Group by hour using Python
            time_groups = []
            for hour in range(24):
                hour_start = start_time.replace(hour=hour, minute=0, second=0, microsecond=0)
                hour_end = hour_start + timedelta(hours=1)
                
                hour_mentions = mentions.filter(published_at__gte=hour_start, published_at__lt=hour_end)
                hour_sentiment = sentiment_data.filter(mention__in=hour_mentions)
                
                time_groups.append({
                    'hour': hour,
                    'positive': hour_sentiment.filter(sentiment_label='positive').count(),
                    'negative': hour_sentiment.filter(sentiment_label='negative').count(),
                    'neutral': hour_sentiment.filter(sentiment_label='neutral').count()
                })
        else:
            # Group by day using Python
            time_groups = []
            current_date = start_time.date()
            end_date = now.date()
            
            while current_date <= end_date:
                day_start = timezone.make_aware(datetime.combine(current_date, datetime.min.time()))
                day_end = day_start + timedelta(days=1)
                
                day_mentions = mentions.filter(published_at__gte=day_start, published_at__lt=day_end)
                day_sentiment = sentiment_data.filter(mention__in=day_mentions)
                
                time_groups.append({
                    'date': current_date.strftime('%Y-%m-%d'),
                    'positive': day_sentiment.filter(sentiment_label='positive').count(),
                    'negative': day_sentiment.filter(sentiment_label='negative').count(),
                    'neutral': day_sentiment.filter(sentiment_label='neutral').count()
                })
                current_date += timedelta(days=1)
        
        # Sentiment by source
        sentiment_by_source = sentiment_data.values(
            'mention__source'
        ).annotate(
            positive=Count('id', filter=Q(sentiment_label='positive')),
            negative=Count('id', filter=Q(sentiment_label='negative')),
            neutral=Count('id', filter=Q(sentiment_label='neutral'))
        )
        
        # Top mentions - limit to reasonable amount for better performance
        top_mentions = mentions.select_related('keyword').order_by('-published_at')[:25]  # Reduced from 50 to 25 for better performance
        
        print(f"Top mentions found: {top_mentions.count()}")
        for mention in top_mentions:
            print(f"  - {mention.keyword.name}: {mention.content[:50]}...")
        
        response_data = {
            'sentiment_counts': list(sentiment_counts),
            'sentiment_over_time': time_groups,
            'sentiment_by_source': list(sentiment_by_source),
            'top_mentions': MentionSerializer(top_mentions, many=True).data,
            'total_mentions': mentions.count(),
            'time_range': time_range
        }
        
        print(f"Response data keys: {response_data.keys()}")
        print(f"Total mentions in response: {response_data['total_mentions']}")
        print(f"Top mentions in response: {len(response_data['top_mentions'])}")
        
        return Response(response_data)


class TrendTrackerAPIView(APIView):
    """Get trend tracking data for dashboard"""
    
    def get(self, request):
        keyword = request.query_params.get('keyword', '')
        time_range = request.query_params.get('time_range', '30d')
        
        # Calculate time range
        now = timezone.now()
        if time_range == '7d':
            start_time = now - timedelta(days=7)
        elif time_range == '30d':
            start_time = now - timedelta(days=30)
        elif time_range == '90d':
            start_time = now - timedelta(days=90)
        else:
            start_time = now - timedelta(days=30)
        
        # Filter mentions by time and keyword
        mentions_filter = Q(published_at__gte=start_time)
        if keyword:
            mentions_filter &= Q(keyword__name__icontains=keyword)
        
        mentions = Mention.objects.filter(mentions_filter)
        
        # Trending topics
        trending_topics = Topic.objects.filter(
            mentions__mention__in=mentions
        ).annotate(
            mention_count=Count('mentions__mention'),
            avg_relevance=Avg('mentions__relevance_score')
        ).order_by('-mention_count')[:10]
        
        # Mentions over time - Always group by day for better chart visualization
        mentions_over_time = []
        current_date = start_time.date()
        end_date = now.date()
        
        while current_date <= end_date:
            day_start = timezone.make_aware(datetime.combine(current_date, datetime.min.time()))
            day_end = day_start + timedelta(days=1)
            
            day_count = mentions.filter(published_at__gte=day_start, published_at__lt=day_end).count()
            
            mentions_over_time.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'count': day_count
            })
            current_date += timedelta(days=1)
        
        # Keyword frequency - fix data structure for frontend
        keyword_frequency = Keyword.objects.filter(
            mentions__in=mentions
        ).annotate(
            mention_count=Count('mentions')
        ).order_by('-mention_count')[:10]
        
        # Mentions over time - ensure proper data structure
        mentions_over_time = []
        current_date = start_time.date()
        end_date = now.date()
        
        while current_date <= end_date:
            day_start = timezone.make_aware(datetime.combine(current_date, datetime.min.time()))
            day_end = day_start + timedelta(days=1)
            
            day_count = mentions.filter(published_at__gte=day_start, published_at__lt=day_end).count()
            
            mentions_over_time.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'count': day_count
            })
            current_date += timedelta(days=1)
        
        return Response({
            'trending_topics': [
                {
                    'name': topic.name,
                    'mention_count': topic.mention_count,
                    'avg_relevance': topic.avg_relevance or 0
                }
                for topic in trending_topics
            ],
            'mentions_over_time': mentions_over_time,
            'keyword_frequency': [
                {
                    'name': kw.name,
                    'frequency': kw.mention_count
                }
                for kw in keyword_frequency
            ],
            'total_mentions': mentions.count(),
            'time_range': time_range
        })


class DashboardStatsAPIView(APIView):
    """Get overall dashboard statistics"""
    
    def get(self, request):
        keyword = request.query_params.get('keyword', '')
        
        # Base filter
        mentions_filter = Q()
        if keyword:
            mentions_filter = Q(keyword__name__icontains=keyword)
        
        mentions = Mention.objects.filter(mentions_filter)
        
        # Last 24 hours
        last_24h = timezone.now() - timedelta(hours=24)
        mentions_24h = mentions.filter(published_at__gte=last_24h)
        
        # Sentiment analysis
        sentiment_data = SentimentAnalysis.objects.filter(
            mention__in=mentions_24h
        )
        
        total_sentiment = sentiment_data.count()
        if total_sentiment > 0:
            positive_pct = (sentiment_data.filter(sentiment_label='positive').count() / total_sentiment) * 100
            negative_pct = (sentiment_data.filter(sentiment_label='negative').count() / total_sentiment) * 100
        else:
            positive_pct = negative_pct = 0
        
        # Trend calculation (compare with previous 24h)
        prev_24h = last_24h - timedelta(hours=24)
        mentions_prev_24h = mentions.filter(
            published_at__gte=prev_24h,
            published_at__lt=last_24h
        ).count()
        
        current_24h = mentions_24h.count()
        
        # Fix trend calculation to avoid division by zero and incorrect percentages
        if mentions_prev_24h > 0:
            trend_pct = ((current_24h - mentions_prev_24h) / mentions_prev_24h) * 100
        else:
            # If no previous mentions, trend is neutral (0%)
            trend_pct = 0
        
        # Ensure trend percentage is reasonable (not always 100%)
        trend_pct = max(-100, min(100, trend_pct))  # Clamp between -100% and 100%
        
        return Response({
            'overall_sentiment': round(positive_pct, 1),
            'mentions_24h': current_24h,
            'positive_trend': round(positive_pct - negative_pct, 1),
            'negative_trend': round(trend_pct, 1),
            'total_keywords': Keyword.objects.count(),
            'total_mentions': mentions.count()
        })


class AlertsAPIView(APIView):
    """Get alerts and notifications"""
    
    def get(self, request):
        keyword = request.query_params.get('keyword', '')
        
        # Base filter
        mentions_filter = Q()
        if keyword:
            mentions_filter = Q(keyword__name__icontains=keyword)
        
        mentions = Mention.objects.filter(mentions_filter)
        
        # Get recent mentions with high urgency
        high_urgency_mentions = SentimentAnalysis.objects.filter(
            mention__in=mentions,
            urgency_score__gte=0.7
        ).select_related('mention', 'mention__keyword').order_by('-mention__published_at')[:10]
        
        alerts = []
        for sentiment in high_urgency_mentions:
            mention = sentiment.mention
            urgency = 'Critical' if sentiment.urgency_score >= 0.9 else 'High' if sentiment.urgency_score >= 0.7 else 'Moderate'
            
            alerts.append({
                'urgency': urgency,
                'summary': f'{urgency} urgency mention for "{mention.keyword.name}" from {mention.source}',
                'timestamp': mention.published_at.strftime('%Y-%m-%d %H:%M'),
                'status': 'Pending',
                'mention_id': mention.id,
                'sentiment': sentiment.sentiment_label,
                'content': mention.content[:100] + '...' if len(mention.content) > 100 else mention.content
            })
        
        return Response({
            'alerts': alerts,
            'total_alerts': len(alerts)
        })


@api_view(['GET'])
def health_check(request):
    """Health check endpoint"""
    return Response({'status': 'healthy', 'timestamp': timezone.now()})