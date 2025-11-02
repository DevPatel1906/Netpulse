from django.core.management.base import BaseCommand
from tracker.models import Keyword, Mention, SentimentAnalysis
from tracker.tasks import fetch_mentions_for_keyword
from django.utils import timezone

class Command(BaseCommand):
    help = 'Test keyword search functionality'

    def add_arguments(self, parser):
        parser.add_argument('keyword', type=str, help='Keyword to search for')

    def handle(self, *args, **options):
        keyword_name = options['keyword']
        
        self.stdout.write(f"Testing keyword search for: {keyword_name}")
        
        # Check if keyword exists
        try:
            # Handle multiple keywords with similar names
            keywords = Keyword.objects.filter(name__iexact=keyword_name)
            if keywords.count() > 1:
                self.stdout.write(f"Multiple keywords found for '{keyword_name}':")
                for kw in keywords:
                    mentions_count = Mention.objects.filter(keyword=kw).count()
                    sources = Mention.objects.filter(keyword=kw).values_list('source', flat=True).distinct()
                    self.stdout.write(f"  - {kw.name} (ID: {kw.id}): {mentions_count} mentions, sources: {list(sources)}")
                
                # Use the keyword with the most mentions
                keyword = max(keywords, key=lambda k: Mention.objects.filter(keyword=k).count())
                self.stdout.write(f"Using keyword with most mentions: {keyword.name} (ID: {keyword.id})")
            else:
                keyword = keywords.first()
                self.stdout.write(f"Keyword found: {keyword.name} (ID: {keyword.id})")
        except Exception as e:
            self.stdout.write(f"Error finding keyword: {e}")
            self.stdout.write(f"Creating new keyword '{keyword_name}'...")
            keyword = Keyword.objects.create(name=keyword_name.lower())
            self.stdout.write(f"Created keyword: {keyword.name} (ID: {keyword.id})")
        
        # Check existing mentions
        existing_mentions = Mention.objects.filter(keyword=keyword)
        self.stdout.write(f"Existing mentions for '{keyword_name}': {existing_mentions.count()}")
        
        if existing_mentions.count() > 0:
            self.stdout.write("Sample mentions:")
            for mention in existing_mentions[:3]:
                self.stdout.write(f"  - {mention.source}: {mention.content[:100]}...")
                if hasattr(mention, 'sentiment'):
                    self.stdout.write(f"    Sentiment: {mention.sentiment.sentiment_label}")
        
        # Trigger the fetch task
        self.stdout.write("Triggering fetch task...")
        try:
            result = fetch_mentions_for_keyword(keyword.id, keyword_name)
            self.stdout.write(f"Task result: {result}")
        except Exception as e:
            self.stdout.write(f"Error running task: {e}")
        
        # Check for new mentions
        new_mentions = Mention.objects.filter(keyword=keyword)
        self.stdout.write(f"Total mentions after fetch: {new_mentions.count()}")
        
        if new_mentions.count() > existing_mentions.count():
            self.stdout.write("New mentions found:")
            for mention in new_mentions.exclude(id__in=existing_mentions.values_list('id', flat=True))[:5]:
                self.stdout.write(f"  - {mention.source}: {mention.content[:100]}...")
                if hasattr(mention, 'sentiment'):
                    self.stdout.write(f"    Sentiment: {mention.sentiment.sentiment_label}")
        else:
            self.stdout.write("No new mentions were added.")
        
        self.stdout.write(self.style.SUCCESS('Keyword search test completed!'))
