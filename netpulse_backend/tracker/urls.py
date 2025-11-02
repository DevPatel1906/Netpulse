# tracker/urls.py
from django.urls import path
from .views import (
    MentionListAPIView, 
    MentionSourceCountsAPIView,
    KeywordSearchAPIView,
    SentimentAnalysisAPIView,
    TrendTrackerAPIView,
    DashboardStatsAPIView,
    AlertsAPIView,
    health_check
)

urlpatterns = [
    path('mentions/', MentionListAPIView.as_view(), name='mention-list'),
    path('mentions/source-counts/', MentionSourceCountsAPIView.as_view(), name='mention-source-counts'),
    path('keywords/search/', KeywordSearchAPIView.as_view(), name='keyword-search'),
    path('sentiment/', SentimentAnalysisAPIView.as_view(), name='sentiment-analysis'),
    path('trends/', TrendTrackerAPIView.as_view(), name='trend-tracker'),
    path('dashboard/stats/', DashboardStatsAPIView.as_view(), name='dashboard-stats'),
    path('alerts/', AlertsAPIView.as_view(), name='alerts'),
    path('health/', health_check, name='health-check'),
]