from typing import List
from src.utils.logging import get_logger
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.decomposition import LatentDirichletAllocation
import re

logger = get_logger(__name__)

class TopicAnalyzer:
    def __init__(self, n_topics: int = 3):
        self.n_topics = n_topics
        # Use TfidfVectorizer with better parameters for topic extraction
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=1000,
            min_df=2,
            max_df=0.8,
            ngram_range=(1, 2)  # Include bigrams for better context
        )
        self.lda = LatentDirichletAllocation(n_components=n_topics, random_state=42, max_iter=10)

    def analyze(self, texts: List[str]) -> List[str]:
        try:
            logger.info("Running topic analysis on texts.")
            
            # Preprocess texts to remove noise
            cleaned_texts = [self._clean_text(text) for text in texts if text and len(text.strip()) > 10]
            
            if len(cleaned_texts) < 2:
                logger.warning("Insufficient text data for topic analysis.")
                return ["General Discussion: conversation, discussion, community"]
            
            X = self.vectorizer.fit_transform(cleaned_texts)
            self.lda.fit(X)
            topics = []
            
            feature_names = self.vectorizer.get_feature_names_out()
            
            for idx, topic in enumerate(self.lda.components_):
                # Get top words with better filtering
                top_indices = topic.argsort()[-10:][::-1]
                top_words = [feature_names[i] for i in top_indices]
                
                # Filter and clean the words
                filtered_words = self._filter_topic_words(top_words)
                
                if filtered_words:
                    # Create a meaningful topic name
                    topic_name = self._generate_topic_name(filtered_words)
                    topics.append(f"{topic_name}: {', '.join(filtered_words[:5])}")
                
            logger.info("Topic analysis complete.")
            return topics if topics else ["General Discussion: conversation, discussion, community"]
        except Exception as e:
            logger.error(f"Topic analysis failed: {e}")
            return ["General Discussion: conversation, discussion, community"]
    
    def _clean_text(self, text: str) -> str:
        """Clean text for better topic analysis."""
        # Remove URLs, mentions, and special characters
        text = re.sub(r'http\S+|www\S+|@\w+|#\w+', '', text)
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip().lower()
    
    def _filter_topic_words(self, words: List[str]) -> List[str]:
        """Filter out inappropriate or meaningless words from topics."""
        # Expanded list of words to filter out
        filter_words = {
            'bro', 'shit', 'fuck', 'damn', 'ass', 'hell', 'crap', 'wtf', 'lol', 'lmao', 'omg',
            'like', 'just', 'really', 'think', 'know', 'get', 'go', 'see', 'want', 'need',
            'good', 'bad', 'nice', 'cool', 'awesome', 'great', 'ok', 'okay', 'yeah', 'yes',
            'no', 'maybe', 'probably', 'definitely', 'actually', 'basically', 'literally',
            'edit', 'update', 'thanks', 'thank', 'please', 'sorry', 'excuse', 'people',
            'thing', 'stuff', 'way', 'time', 'day', 'year', 'make', 'take', 'give',
            'reddit', 'post', 'comment', 'sub', 'subreddit', 'thread', 'op'
        }
        
        filtered = []
        for word in words:
            word_clean = word.lower().strip()
            # Keep words that are meaningful and not in filter list
            if (len(word_clean) > 2 and 
                word_clean not in filter_words and 
                word_clean.isalpha() and
                not word_clean.startswith(('http', 'www'))):
                filtered.append(word_clean)
        
        return filtered[:8]  # Return top 8 meaningful words
    
    def _generate_topic_name(self, words: List[str]) -> str:
        """Generate a meaningful topic name based on keywords."""
        if not words:
            return "General Discussion"
        
        # Topic name mapping based on common themes
        topic_themes = {
            'technology': ['tech', 'computer', 'software', 'programming', 'code', 'app', 'digital', 'internet'],
            'gaming': ['game', 'gaming', 'play', 'player', 'console', 'pc', 'steam', 'xbox', 'playstation'],
            'health': ['health', 'medical', 'doctor', 'medicine', 'fitness', 'exercise', 'diet', 'wellness'],
            'finance': ['money', 'financial', 'investment', 'stock', 'crypto', 'bitcoin', 'trading', 'economy'],
            'education': ['school', 'university', 'college', 'student', 'learning', 'education', 'study', 'academic'],
            'entertainment': ['movie', 'film', 'music', 'show', 'series', 'book', 'art', 'entertainment'],
            'sports': ['sport', 'football', 'basketball', 'soccer', 'baseball', 'team', 'athlete', 'competition'],
            'lifestyle': ['life', 'lifestyle', 'home', 'family', 'relationship', 'travel', 'food', 'cooking'],
            'work': ['work', 'job', 'career', 'business', 'professional', 'office', 'company', 'employment']
        }
        
        # Check if words match any theme
        for theme, keywords in topic_themes.items():
            if any(word in keywords for word in words[:3]):
                return theme.title() + " Discussion"
        
        # Default to using the first meaningful word
        return words[0].title() + " Related Topics"
