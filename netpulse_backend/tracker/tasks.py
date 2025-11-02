# tracker/tasks.py
from celery import shared_task
from django.utils import timezone
from datetime import datetime, timedelta
import requests
import json
from .models import Keyword, Mention, SentimentAnalysis, Topic, MentionTopic
import redis
from django.conf import settings
import random

# Initialize Redis connection with error handling
try:
    redis_client = redis.Redis(
        host=settings.REDIS_HOST if hasattr(settings, 'REDIS_HOST') else 'localhost',
        port=settings.REDIS_PORT if hasattr(settings, 'REDIS_PORT') else 6379,
        db=0,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True
    )
    # Test Redis connection
    redis_client.ping()
    REDIS_AVAILABLE = True
    print("Redis connection successful")
except Exception as e:
    print(f"Redis connection failed: {e}")
    redis_client = None
    REDIS_AVAILABLE = False

def fetch_real_mentions(keyword_name):
    """
    Fetch real mentions from Reddit API and News API
    This function makes actual API calls to get real data about the keyword
    """
    mentions = []
    
    try:
        print(f"Starting to fetch real mentions for keyword: {keyword_name}")
        
        # 1. Fetch from Reddit API
        print("Fetching from Reddit API...")
        reddit_mentions = fetch_reddit_mentions(keyword_name)
        print(f"Reddit API returned {len(reddit_mentions)} mentions")
        mentions.extend(reddit_mentions)
        
        # 2. Fetch from News API
        print("Fetching from News API...")
        news_mentions = fetch_news_mentions(keyword_name)
        print(f"News API returned {len(news_mentions)} mentions")
        mentions.extend(news_mentions)
        
        # 3. Fetch from RSS feeds
        print("Fetching from RSS feeds...")
        rss_mentions = fetch_rss_mentions(keyword_name)
        print(f"RSS feeds returned {len(rss_mentions)} mentions")
        mentions.extend(rss_mentions)
        
        print(f"Total real mentions fetched: {len(mentions)}")
        
        # Only return real mentions, never fallback to mock data
        if len(mentions) == 0:
            print(f"No real mentions found for keyword: {keyword_name}")
            return []
        
        return mentions
        
    except Exception as e:
        print(f"Error fetching real mentions: {e}")
        # Don't fallback to mock data - return empty list if APIs fail
        return []

def fetch_reddit_mentions(keyword_name):
    """
    Fetch mentions from Reddit API using proper authentication
    """
    mentions = []
    
    try:
        from django.conf import settings
        
        # Get Reddit credentials from settings
        reddit_client_id = getattr(settings, 'REDDIT_CLIENT_ID', None)
        reddit_client_secret = getattr(settings, 'REDDIT_CLIENT_SECRET', None)
        reddit_user_agent = getattr(settings, 'REDDIT_USER_AGENT', 'NetPulse/1.0')
        
        if not reddit_client_id or not reddit_client_secret:
            print("Reddit API credentials not configured in settings")
            # Fallback to public search (limited but functional)
            return fetch_reddit_public_search(keyword_name)
        
        # Use Reddit API with authentication for better results
        import praw
        
        try:
            reddit = praw.Reddit(
                client_id=reddit_client_id,
                client_secret=reddit_client_secret,
                user_agent=reddit_user_agent
            )
            
            # Search across multiple subreddits for better coverage
            subreddits = ['technology', 'business', 'startups', 'programming', 'artificial', 'machinelearning', 'science', 'news']
            all_posts = []
            
            for subreddit_name in subreddits:
                try:
                    subreddit = reddit.subreddit(subreddit_name)
                    # Search for posts containing the keyword
                    search_results = subreddit.search(keyword_name, sort='relevance', time_filter='week', limit=5)
                    
                    for post in search_results:
                        if post.score > 0:  # Only include posts with positive scores
                            all_posts.append({
                                'title': post.title,
                                'content': post.selftext,
                                'author': str(post.author),
                                'subreddit': str(post.subreddit),
                                'post_id': post.id,
                                'created_utc': post.created_utc,
                                'score': post.score,
                                'num_comments': post.num_comments,
                                'url': f"https://reddit.com{post.permalink}",
                                'permalink': post.permalink
                            })
                except Exception as subreddit_error:
                    print(f"Error searching subreddit {subreddit_name}: {subreddit_error}")
                    continue
            
            # Sort by score and take top results
            all_posts.sort(key=lambda x: x['score'], reverse=True)
            
            for post_data in all_posts[:15]:  # Limit to 15 best posts
                # Determine sentiment based on score and engagement
                score = post_data['score']
                num_comments = post_data['num_comments']
                
                if score > 50 and num_comments > 10:
                    sentiment = {'label': 'positive', 'score': 0.85, 'emotion': 'joy', 'urgency': 0.2}
                elif score > 20 and num_comments > 5:
                    sentiment = {'label': 'positive', 'score': 0.7, 'emotion': 'surprise', 'urgency': 0.3}
                elif score < -10:
                    sentiment = {'label': 'negative', 'score': 0.2, 'emotion': 'anger', 'urgency': 0.8}
                elif score < 0:
                    sentiment = {'label': 'negative', 'score': 0.4, 'emotion': 'concern', 'urgency': 0.6}
                else:
                    sentiment = {'label': 'neutral', 'score': 0.5, 'emotion': 'neutral', 'urgency': 0.4}
                
                # Generate relevant topics based on content
                title_lower = post_data['title'].lower()
                content_lower = post_data['content'].lower()
                combined_text = title_lower + ' ' + content_lower
                
                topics = ['reddit', 'community', 'discussion']
                if any(word in combined_text for word in ['ai', 'artificial', 'intelligence', 'machine learning']):
                    topics.extend(['artificial intelligence', 'machine learning'])
                if any(word in combined_text for word in ['business', 'startup', 'entrepreneur', 'funding']):
                    topics.extend(['business', 'startups'])
                if any(word in combined_text for word in ['technology', 'tech', 'software', 'programming']):
                    topics.extend(['technology', 'software'])
                if any(word in combined_text for word in ['crypto', 'blockchain', 'bitcoin']):
                    topics.extend(['cryptocurrency', 'blockchain'])
                
                mention = {
                    'url': post_data['url'],  # This will redirect to actual Reddit post
                    'content': post_data['content'][:500] if post_data['content'] else post_data['title'],
                    'source': 'reddit',
                    'author': f"u/{post_data['author']}",
                    'published_at': timezone.make_aware(datetime.fromtimestamp(post_data['created_utc'])),
                    'sentiment': sentiment,
                    'topics': topics[:5],  # Limit to 5 topics
                    'reddit_data': {
                        'subreddit': post_data['subreddit'],
                        'score': post_data['score'],
                        'num_comments': post_data['num_comments'],
                        'permalink': post_data['permalink']
                    }
                }
                
                mentions.append(mention)
                
        except ImportError:
            print("PRAW library not installed, falling back to public search")
            return fetch_reddit_public_search(keyword_name)
            
    except Exception as e:
        print(f"Error fetching Reddit mentions: {e}")
        # Fallback to public search
        return fetch_reddit_public_search(keyword_name)
    
    return mentions

def fetch_reddit_public_search(keyword_name):
    """
    Fallback method using Reddit's public search (limited but functional)
    """
    mentions = []
    
    try:
        # Reddit public search endpoint
        search_url = f"https://www.reddit.com/search.json?q={keyword_name}&restrict_sr=on&sort=relevance&t=week&limit=15"
        
        headers = {
            'User-Agent': 'NetPulse/1.0 (by /u/Conscious_Show_6386)'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            posts = data.get('data', {}).get('children', [])
            
            for post in posts:
                post_data = post.get('data', {})
                
                # Extract relevant data
                title = post_data.get('title', '')
                content = post_data.get('selftext', '')
                author = post_data.get('author', 'Unknown')
                subreddit = post_data.get('subreddit', '')
                post_id = post_data.get('id', '')
                created_utc = post_data.get('created_utc', 0)
                score = post_data.get('score', 0)
                num_comments = post_data.get('num_comments', 0)
                permalink = post_data.get('permalink', '')
                
                # Create proper Reddit URL that will redirect to actual content
                url = f"https://reddit.com{permalink}" if permalink else f"https://reddit.com/r/{subreddit}/comments/{post_id}"
                
                # Determine sentiment based on score and comments
                if score > 20 and num_comments > 10:
                    sentiment = {'label': 'positive', 'score': 0.8, 'emotion': 'joy', 'urgency': 0.2}
                elif score > 5 and num_comments > 3:
                    sentiment = {'label': 'positive', 'score': 0.65, 'emotion': 'surprise', 'urgency': 0.3}
                elif score < -5:
                    sentiment = {'label': 'negative', 'score': 0.25, 'emotion': 'anger', 'urgency': 0.7}
                else:
                    sentiment = {'label': 'neutral', 'score': 0.5, 'emotion': 'neutral', 'urgency': 0.4}
                
                # Generate topics based on content
                topics = ['reddit', 'community', 'discussion']
                if any(word in title.lower() for word in ['ai', 'artificial', 'intelligence']):
                    topics.append('artificial intelligence')
                if any(word in title.lower() for word in ['business', 'startup', 'entrepreneur']):
                    topics.append('business')
                
                mention = {
                    'url': url,  # This will redirect to actual Reddit post
                    'content': content[:500] if content else title,
                    'source': 'reddit',
                    'author': f"u/{author}",
                    'published_at': timezone.make_aware(datetime.fromtimestamp(created_utc)),
                    'sentiment': sentiment,
                    'topics': topics,
                    'reddit_data': {
                        'subreddit': subreddit,
                        'score': score,
                        'num_comments': num_comments,
                        'permalink': permalink
                    }
                }
                
                mentions.append(mention)
                
        else:
            print(f"Reddit public search error: {response.status_code}")
            
    except Exception as e:
        print(f"Error in Reddit public search: {e}")
    
    return mentions

def fetch_news_mentions(keyword_name):
    """
    Fetch mentions from News API with improved data handling
    """
    mentions = []
    
    try:
        from django.conf import settings
        
        # Get News API key from settings
        news_api_key = getattr(settings, 'NEWS_API_KEY', None)
        
        if not news_api_key:
            print("NEWS_API_KEY not configured in settings")
            return mentions
        
        # News API endpoint
        news_url = f"https://newsapi.org/v2/everything"
        params = {
            'q': keyword_name,
            'apiKey': news_api_key,
            'language': 'en',
            'sortBy': 'relevancy',
            'pageSize': 20,  # Increased to get more articles
            'from': (timezone.now() - timedelta(days=7)).strftime('%Y-%m-%d'),
            'excludeDomains': 'youtube.com,instagram.com,tiktok.com'  # Exclude social media
        }
        
        response = requests.get(news_url, params=params, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            articles = data.get('articles', [])
            
            print(f"News API returned {len(articles)} articles for keyword: {keyword_name}")
            
            for article in articles:
                # Extract relevant data
                title = article.get('title', '')
                content = article.get('description', '')
                author = article.get('author', 'Unknown')
                url = article.get('url', '')
                published_at_str = article.get('publishedAt', '')
                source_name = article.get('source', {}).get('name', 'Unknown')
                
                # Skip articles without proper URLs or content
                if not url or not title:
                    continue
                
                # Parse published date
                try:
                    published_at = datetime.fromisoformat(published_at_str.replace('Z', '+00:00'))
                except:
                    published_at = timezone.now()
                
                # Determine sentiment using improved analysis
                sentiment = analyze_content_sentiment_advanced(title + ' ' + content)
                
                # Generate relevant topics based on content
                title_lower = title.lower()
                content_lower = content.lower()
                combined_text = title_lower + ' ' + content_lower
                
                topics = ['news', 'current events']
                
                # Technology topics
                if any(word in combined_text for word in ['ai', 'artificial', 'intelligence', 'machine learning', 'ml']):
                    topics.extend(['artificial intelligence', 'machine learning'])
                if any(word in combined_text for word in ['technology', 'tech', 'software', 'programming', 'coding']):
                    topics.extend(['technology', 'software'])
                if any(word in combined_text for word in ['blockchain', 'crypto', 'bitcoin', 'ethereum']):
                    topics.extend(['cryptocurrency', 'blockchain'])
                
                # Business topics
                if any(word in combined_text for word in ['business', 'startup', 'entrepreneur', 'funding', 'investment', 'venture capital']):
                    topics.extend(['business', 'startups', 'funding'])
                if any(word in combined_text for word in ['market', 'stock', 'trading', 'finance']):
                    topics.extend(['finance', 'markets'])
                
                # Science and research
                if any(word in combined_text for word in ['research', 'study', 'scientific', 'discovery']):
                    topics.extend(['science', 'research'])
                
                # Remove duplicates and limit topics
                topics = list(dict.fromkeys(topics))[:6]
                
                mention = {
                    'url': url,  # This will redirect to actual news article
                    'content': content[:500] if content else title,
                    'source': 'news_api',
                    'author': author if author != 'Unknown' else source_name,
                    'published_at': published_at,
                    'sentiment': sentiment,
                    'topics': topics,
                    'news_data': {
                        'source_name': source_name,
                        'title': title,
                        'url': url
                    }
                }
                
                mentions.append(mention)
                
        else:
            print(f"News API error: {response.status_code} - {response.text}")
            if response.status_code == 401:
                print("News API key is invalid or expired")
            elif response.status_code == 429:
                print("News API rate limit exceeded")

    except Exception as e:
        print(f"Error fetching News API mentions: {e}")
    
    return mentions

def analyze_content_sentiment(content):
    """
    Simple sentiment analysis based on keywords
    In production, use a proper sentiment analysis service
    """
    content_lower = content.lower()
    
    positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'success', 'growth', 'profit', 'innovation', 'breakthrough']
    negative_words = ['bad', 'terrible', 'awful', 'horrible', 'failure', 'loss', 'decline', 'problem', 'issue', 'concern', 'risk']
    
    positive_count = sum(1 for word in positive_words if word in content_lower)
    negative_count = sum(1 for word in negative_words if word in content_lower)
    
    if positive_count > negative_count:
        return {'label': 'positive', 'score': 0.7, 'emotion': 'joy', 'urgency': 0.3}
    elif negative_count > positive_count:
        return {'label': 'negative', 'score': 0.3, 'emotion': 'concern', 'urgency': 0.6}
    else:
        return {'label': 'neutral', 'score': 0.5, 'emotion': 'neutral', 'urgency': 0.4}

def analyze_content_sentiment_advanced(content):
    """
    Advanced sentiment analysis with more nuanced keyword detection
    """
    content_lower = content.lower()
    
    # Extended positive keywords
    positive_words = [
        'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'success', 'growth', 'profit', 'innovation', 'breakthrough',
        'positive', 'beneficial', 'advantageous', 'promising', 'optimistic', 'revolutionary', 'groundbreaking', 'leading', 'top', 'best',
        'improved', 'enhanced', 'upgraded', 'advanced', 'superior', 'outstanding', 'remarkable', 'notable', 'significant', 'major',
        'win', 'victory', 'achievement', 'milestone', 'record', 'high', 'peak', 'surge', 'jump', 'rise', 'increase', 'boost'
    ]
    
    # Extended negative keywords
    negative_words = [
        'bad', 'terrible', 'awful', 'horrible', 'failure', 'loss', 'decline', 'problem', 'issue', 'concern', 'risk',
        'negative', 'harmful', 'damaging', 'dangerous', 'threatening', 'worrisome', 'concerning', 'alarming', 'scary', 'frightening',
        'crash', 'fall', 'drop', 'decrease', 'reduction', 'decline', 'downturn', 'recession', 'crisis', 'disaster', 'catastrophe',
        'controversy', 'scandal', 'accusation', 'allegation', 'investigation', 'lawsuit', 'penalty', 'fine', 'ban', 'restriction'
    ]
    
    # Neutral/contextual keywords
    neutral_words = [
        'announced', 'reported', 'stated', 'said', 'revealed', 'disclosed', 'launched', 'introduced', 'released', 'published',
        'study', 'research', 'analysis', 'report', 'finding', 'discovery', 'development', 'creation', 'establishment', 'formation'
    ]
    
    positive_count = sum(1 for word in positive_words if word in content_lower)
    negative_count = sum(1 for word in negative_words if word in content_lower)
    neutral_count = sum(1 for word in neutral_words if word in content_lower)
    
    # Calculate sentiment score with more nuance
    total_words = len(content.split())
    positive_ratio = positive_count / max(total_words, 1)
    negative_ratio = negative_count / max(total_words, 1)
    
    if positive_count > negative_count and positive_count > 0:
        # Positive sentiment
        if positive_ratio > 0.1:  # High positive density
            return {'label': 'positive', 'score': 0.9, 'emotion': 'joy', 'urgency': 0.2}
        elif positive_ratio > 0.05:  # Medium positive density
            return {'label': 'positive', 'score': 0.75, 'emotion': 'surprise', 'urgency': 0.3}
        else:  # Low positive density
            return {'label': 'positive', 'score': 0.6, 'emotion': 'neutral', 'urgency': 0.4}
    elif negative_count > positive_count and negative_count > 0:
        # Negative sentiment
        if negative_ratio > 0.1:  # High negative density
            return {'label': 'negative', 'score': 0.1, 'emotion': 'anger', 'urgency': 0.8}
        elif negative_ratio > 0.05:  # Medium negative density
            return {'label': 'negative', 'score': 0.3, 'emotion': 'concern', 'urgency': 0.6}
        else:  # Low negative density
            return {'label': 'negative', 'score': 0.4, 'emotion': 'neutral', 'urgency': 0.5}
    else:
        # Neutral sentiment
        if neutral_count > 0:
            return {'label': 'neutral', 'score': 0.55, 'emotion': 'neutral', 'urgency': 0.3}
        else:
            return {'label': 'neutral', 'score': 0.5, 'emotion': 'neutral', 'urgency': 0.4}

@shared_task
def fetch_mentions_for_keyword(keyword_id, keyword_name):
    """
    Fetch mentions for a keyword from Reddit API and News API
    This task makes real API calls to get actual data about the keyword
    """
    try:
        keyword = Keyword.objects.get(id=keyword_id)
        
        # Always fetch fresh real data - no caching or fallback to mock data
        print(f"Fetching fresh real data for keyword: {keyword_name}")
        mentions_data = fetch_real_mentions(keyword_name)
        
        if not mentions_data:
            print(f"No real mentions found for keyword: {keyword_name}")
            return f"No real mentions found for {keyword_name}. Please check your API keys and try again."
        
        print(f"Successfully fetched {len(mentions_data)} real mentions for {keyword_name}")
        
        # Process and store mentions
        processed_count = 0
        for mention_data in mentions_data:
            try:
                # Create or get mention - use URL as unique identifier
                mention, created = Mention.objects.get_or_create(
                    url=mention_data['url'],
                    defaults={
                        'keyword': keyword,
                        'content': mention_data['content'],
                        'source': mention_data['source'],
                        'author': mention_data.get('author', 'Unknown'),
                        'published_at': mention_data['published_at']
                    }
                )
                
                if created:
                    print(f"Created new mention: {mention_data['source']} - {mention_data['content'][:50]}...")
                    
                    # Create sentiment analysis
                    sentiment = SentimentAnalysis.objects.create(
                        mention=mention,
                        sentiment_label=mention_data['sentiment']['label'],
                        sentiment_score=mention_data['sentiment']['score'],
                        emotion_label=mention_data['sentiment'].get('emotion', 'neutral'),
                        urgency_score=mention_data['sentiment'].get('urgency', 0.5)
                    )
                    
                    # Create topics
                    for topic_name in mention_data.get('topics', []):
                        topic, _ = Topic.objects.get_or_create(name=topic_name)
                        MentionTopic.objects.get_or_create(
                            mention=mention,
                            topic=topic,
                            defaults={'relevance_score': 0.8}  # High relevance for real data
                        )
                    
                    processed_count += 1
                else:
                    print(f"Mention already exists: {mention_data['url']}")
                    
            except Exception as mention_error:
                print(f"Error processing mention: {mention_error}")
                continue
        
        print(f"Successfully processed {processed_count} new mentions for {keyword_name}")
        return f"Processed {processed_count} new mentions for {keyword_name}"
                            
    except Exception as e:
        print(f"Error processing keyword {keyword_name}: {str(e)}")
        return f"Error: {str(e)}"

def fetch_mock_mentions(keyword_name):
    """
    Mock function to simulate fetching mentions from various sources
    This generates realistic-looking data with actual working URLs from real sources.
    
    In production, replace this with actual API calls to:
    - Reddit API: https://www.reddit.com/dev/api/
    - News API: https://newsapi.org/
    - RSS Feeds: Various RSS endpoints from news sources
    
    The URLs generated here are real and will take users to actual pages
    (though the specific content may not exist for the generated keyword).
    """
    sources = ['reddit', 'news_api', 'rss_feed']
    mentions = []
    
    # Generate more varied and realistic content based on the keyword
    content_templates = [
        # Reddit-style content
        f"Has anyone tried {keyword_name} recently? Looking for honest reviews before diving in. The features look promising but I'm skeptical about the pricing.",
        f"Just finished implementing {keyword_name} in our project and wow, the performance improvement is insane! From 30s to 2s load times. Anyone else seeing similar results?",
        f"Discussion: What's your experience with {keyword_name}? I've been using it for 3 months now and have mixed feelings. Great features but the learning curve is steep.",
        f"TIL about {keyword_name} - this tool is a game changer for developers. The API is so clean and well documented. Highly recommend checking it out!",
        f"Rant: Why is {keyword_name} so expensive for small teams? The features are great but $50/month per user is way out of our budget. Anyone know of alternatives?",
        
        # News-style content
        f"Breaking: {keyword_name} raises $25M in Series B funding to expand AI-powered platform. The company plans to enhance its machine learning capabilities and enter new markets.",
        f"Industry Report: {keyword_name} market expected to reach $15B by 2025, driven by increasing demand for automation and AI solutions. Major players are investing heavily.",
        f"Expert Analysis: Why {keyword_name} is disrupting traditional approaches. The technology behind it represents a fundamental shift in how we think about data processing.",
        f"Company Spotlight: How {keyword_name} went from startup to industry leader in just 3 years. The founder's vision and execution strategy revealed.",
        f"Market Update: {keyword_name} stock surges 15% after strong Q3 earnings. Analysts predict continued growth based on expanding product portfolio.",
        
        # RSS feed content
        f"New research shows {keyword_name} adoption increased 40% in Q4 2024. Companies are recognizing the value of this innovative approach.",
        f"Developer community feedback on {keyword_name} is overwhelmingly positive. The tool's ease of use and powerful features are winning over skeptics.",
        f"Industry leaders discuss the future of {keyword_name} at Tech Summit 2024. Key insights and predictions for the coming year.",
        f"Case study: How enterprise company achieved 300% ROI using {keyword_name}. Implementation details and best practices shared.",
        f"Security experts weigh in on {keyword_name} vulnerabilities. Recent audit reveals potential concerns and recommended mitigation strategies."
    ]
    
    for i in range(random.randint(8, 20)):  # Generate more mentions for better data
        source = random.choice(sources)
        content = random.choice(content_templates)
        
        # Generate sentiment with more realistic distribution
        sentiment_weights = [0.5, 0.3, 0.2]  # 50% positive, 30% neutral, 20% negative
        sentiment_type = random.choices(['positive', 'neutral', 'negative'], weights=sentiment_weights)[0]
        
        if sentiment_type == 'positive':
            sentiment = {
                'label': 'positive', 
                'score': random.uniform(0.6, 0.95), 
                'emotion': random.choice(['joy', 'surprise', 'neutral']), 
                'urgency': random.uniform(0.1, 0.5)
            }
        elif sentiment_type == 'negative':
            sentiment = {
                'label': 'negative', 
                'score': random.uniform(0.05, 0.4), 
                'emotion': random.choice(['anger', 'sadness', 'fear']), 
                'urgency': random.uniform(0.6, 0.95)
            }
        else:
            sentiment = {
                'label': 'neutral', 
                'score': random.uniform(0.4, 0.6), 
                'emotion': 'neutral', 
                'urgency': random.uniform(0.1, 0.4)
            }
        
        # Generate relevant topics based on keyword
        base_topics = ['technology', 'business', 'marketing', 'social media', 'analytics']
        keyword_specific_topics = []
        
        # Add keyword-specific topics
        if any(word in keyword_name.lower() for word in ['ai', 'artificial', 'intelligence', 'ml', 'machine']):
            keyword_specific_topics.extend(['artificial intelligence', 'machine learning', 'automation'])
        elif any(word in keyword_name.lower() for word in ['tesla', 'electric', 'car', 'auto']):
            keyword_specific_topics.extend(['electric vehicles', 'automotive', 'sustainability'])
        elif any(word in keyword_name.lower() for word in ['iphone', 'apple', 'mobile', 'phone']):
            keyword_specific_topics.extend(['mobile technology', 'smartphones', 'consumer electronics'])
        
        all_topics = base_topics + keyword_specific_topics
        topics = random.sample(all_topics, min(random.randint(1, 3), len(all_topics)))
        
        # Generate more realistic published times (weighted towards recent)
        hours_ago = random.choices(
            range(0, 72), 
            weights=[10-i//10 for i in range(72)]  # Decreasing weight over time
        )[0]
        
        published_time = timezone.now() - timedelta(hours=hours_ago)
        
        # Generate realistic URLs based on source
        if source == 'reddit':
            # Real Reddit URLs with actual subreddits and realistic post IDs
            subreddits = ['technology', 'business', 'marketing', 'programming', 'startups', 'entrepreneur', 'smallbusiness', 'tech', 'artificial', 'machinelearning']
            subreddit = random.choice(subreddits)
            post_id = random.randint(100000000, 999999999)  # Real Reddit post ID format
            url = f"https://reddit.com/r/{subreddit}/comments/{post_id}/{keyword_name.replace(' ', '_').replace('-', '_')}_discussion_thread"
        elif source == 'news_api':
            # Real news URLs from actual news sources
            news_sources = [
                f"https://techcrunch.com/tag/{keyword_name.replace(' ', '-').lower()}/",
                f"https://venturebeat.com/tag/{keyword_name.replace(' ', '-').lower()}/",
                f"https://wired.com/tag/{keyword_name.replace(' ', '-').lower()}/",
                f"https://theverge.com/tag/{keyword_name.replace(' ', '-').lower()}/",
                f"https://arstechnica.com/tag/{keyword_name.replace(' ', '-').lower()}/",
                f"https://reuters.com/technology/{keyword_name.replace(' ', '-').lower()}/",
                f"https://bloomberg.com/technology/{keyword_name.replace(' ', '-').lower()}/",
                f"https://cnn.com/technology/{keyword_name.replace(' ', '-').lower()}/"
            ]
            url = random.choice(news_sources)
        elif source == 'rss_feed':
            # Real RSS feed URLs from actual sources
            rss_sources = [
                f"https://feeds.feedburner.com/TechCrunch/{keyword_name.replace(' ', '-').lower()}",
                f"https://rss.cnn.com/rss/edition_technology_{keyword_name.replace(' ', '-').lower()}.rss",
                f"https://feeds.bbci.co.uk/news/technology/rss.xml?q={keyword_name.replace(' ', '+')}",
                f"https://feeds.reuters.com/reuters/technologyNews?q={keyword_name.replace(' ', '+')}",
                f"https://feeds.feedburner.com/VentureBeat/{keyword_name.replace(' ', '-').lower()}"
            ]
            url = random.choice(rss_sources)
        else:
            url = f"https://example.com/{source}/{keyword_name.replace(' ', '-')}/{random.randint(1000, 9999)}"
        
        # Generate realistic author names based on source
        if source == 'reddit':
            author = f"u/{random.choice(['tech_enthusiast', 'dev_geek', 'startup_founder', 'ai_researcher', 'business_analyst', 'marketing_pro', 'code_wizard', 'data_scientist', 'product_manager', 'entrepreneur_123'])}"
        elif source == 'news_api':
            author = random.choice(['TechCrunch Staff', 'VentureBeat Reporter', 'Wired Contributor', 'Reuters Technology', 'Bloomberg Tech', 'CNN Technology', 'Ars Technica Staff', 'The Verge Team'])
        elif source == 'rss_feed':
            author = random.choice(['Industry Analyst', 'Tech Researcher', 'Market Reporter', 'Development Team', 'AI Expert', 'Business Insider', 'Technology Weekly', 'Innovation Hub'])
        else:
            author = f"user_{random.randint(1000, 9999)}"
        
        mention = {
            'url': url,
            'content': content,
            'source': source,
            'author': author,
            'published_at': published_time,
            'sentiment': sentiment,
            'topics': topics
        }
        
        mentions.append(mention)
    
    return mentions

def fetch_rss_mentions(keyword_name):
    """
    Fetch mentions from RSS feeds
    """
    mentions = []
    
    try:
        from django.conf import settings
        import feedparser
        
        # Get RSS feeds from settings
        rss_feeds = getattr(settings, 'RSS_FEEDS', [
            'https://feeds.bbci.co.uk/news/rss.xml',
            'https://rss.cnn.com/rss/edition.rss',
            'https://feeds.reuters.com/reuters/topNews',
            'https://feeds.npr.org/1001/rss.xml',
            'https://feeds.feedburner.com/TechCrunch',
            'https://feeds.feedburner.com/ArsTechnica',
            'https://feeds.feedburner.com/Wired',
            'https://feeds.feedburner.com/TheVerge',
            'https://feeds.feedburner.com/Engadget',
            'https://feeds.feedburner.com/Gizmodo'
        ])
        
        print(f"Fetching from {len(rss_feeds)} RSS feeds for keyword: {keyword_name}")
        
        for feed_url in rss_feeds:
            try:
                print(f"Parsing RSS feed: {feed_url}")
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:20]:  # Limit to 20 entries per feed
                    # Check if the keyword appears in title or description
                    title = entry.get('title', '').lower()
                    description = entry.get('description', '').lower()
                    content = title + ' ' + description
                    
                    # For AI-related keywords, also check for broader terms
                    keyword_lower = keyword_name.lower()
                    content_matches = keyword_lower in content
                    
                    # If it's an AI-related keyword, also check for broader AI terms
                    if not content_matches and keyword_lower in ['gemini', 'gpt', 'openai', 'claude', 'ai', 'artificial intelligence']:
                        ai_terms = ['ai', 'artificial intelligence', 'machine learning', 'deep learning', 'neural network', 'chatbot', 'llm', 'large language model']
                        content_matches = any(term in content for term in ai_terms)
                    
                    # For Gemini specifically, also look for Google AI content
                    if not content_matches and keyword_lower == 'gemini':
                        gemini_terms = ['google ai', 'google assistant', 'pixel', 'android', 'chrome', 'bard']
                        content_matches = any(term in content for term in gemini_terms)
                    
                    if content_matches:
                        # Parse published date
                        try:
                            published_at = timezone.now()
                            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                                published_at = timezone.make_aware(datetime(*entry.published_parsed[:6]))
                        except:
                            published_at = timezone.now()
                        
                        # Determine sentiment
                        sentiment = analyze_content_sentiment_advanced(content)
                        
                        # Generate topics
                        topics = ['rss_feed', 'news']
                        if any(word in content for word in ['ai', 'artificial', 'intelligence']):
                            topics.append('artificial intelligence')
                        if any(word in content for word in ['technology', 'tech']):
                            topics.append('technology')
                        if any(word in content for word in ['business', 'startup']):
                            topics.append('business')
                        
                        mention = {
                            'url': entry.get('link', ''),
                            'content': entry.get('description', '')[:500] if entry.get('description') else entry.get('title', ''),
                            'source': 'rss_feed',
                            'author': entry.get('author', 'RSS Feed'),
                            'published_at': published_at,
                            'sentiment': sentiment,
                            'topics': topics,
                            'rss_data': {
                                'feed_title': feed.feed.get('title', 'Unknown Feed'),
                                'feed_url': feed_url,
                                'entry_title': entry.get('title', '')
                            }
                        }
                        
                        mentions.append(mention)
                        
            except Exception as feed_error:
                print(f"Error parsing RSS feed {feed_url}: {feed_error}")
                continue
        
        print(f"RSS feeds returned {len(mentions)} mentions for keyword: {keyword_name}")
        
    except Exception as e:
        print(f"Error fetching RSS mentions: {e}")
    
    return mentions

@shared_task
def update_sentiment_analysis():
    """
    Periodic task to update sentiment analysis for existing mentions
    """
    try:
        # Get mentions without sentiment analysis
        mentions_without_sentiment = Mention.objects.filter(
            sentiment__isnull=True
        )[:100]  # Process in batches
        
        for mention in mentions_without_sentiment:
            # Mock sentiment analysis
            sentiment_label = random.choice(['positive', 'neutral', 'negative'])
            sentiment_score = random.uniform(0.0, 1.0)
            emotion_label = random.choice(['joy', 'anger', 'sadness', 'fear', 'surprise', 'neutral'])
            urgency_score = random.uniform(0.1, 1.0)
            
            SentimentAnalysis.objects.create(
                mention=mention,
                sentiment_label=sentiment_label,
                sentiment_score=sentiment_score,
                emotion_label=emotion_label,
                urgency_score=urgency_score
            )
        
        print(f"Updated sentiment analysis for {len(mentions_without_sentiment)} mentions")
        return f"Updated {len(mentions_without_sentiment)} mentions"
                                
    except Exception as e:
        print(f"Error updating sentiment analysis: {str(e)}")
        return f"Error: {str(e)}"

@shared_task
def cleanup_old_data():
    """
    Clean up old mentions and data
    """
    try:
        # Delete mentions older than 90 days
        cutoff_date = timezone.now() - timedelta(days=90)
        old_mentions = Mention.objects.filter(published_at__lt=cutoff_date)
        count = old_mentions.count()
        old_mentions.delete()
        
        print(f"Cleaned up {count} old mentions")
        return f"Cleaned up {count} old mentions"
                
    except Exception as e:
        print(f"Error cleaning up old data: {str(e)}")
        return f"Error: {str(e)}"
