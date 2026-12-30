import unittest
from unittest.mock import patch

from backend.metrics.length import score_length
from backend.metrics.readability import score_readability
from backend.metrics.sentiment import score_sentiment


class MetricTests(unittest.TestCase):
    def test_length_counts_whitespace_as_characters_but_not_words(self):
        self.assertEqual(score_length(" café\t猫\n"), {"words": 2, "chars": 8})
        self.assertEqual(score_length(""), {"words": 0, "chars": 0})
        self.assertEqual(score_length("  \n"), {"words": 0, "chars": 3})

    @patch("backend.metrics.readability.textstat")
    def test_readability_maps_both_scores_to_the_right_keys(self, textstat):
        # Avoid downloading a pronunciation dictionary in an offline test run.
        textstat.flesch_reading_ease.return_value = 83.4
        textstat.flesch_kincaid_grade.return_value = 3.6
        text = "The cat sat on the mat."
        self.assertEqual(
            score_readability(text),
            {"flesch_reading_ease": 83.4, "grade_level": 3.6},
        )
        textstat.flesch_reading_ease.assert_called_once_with(text)
        textstat.flesch_kincaid_grade.assert_called_once_with(text)

    def test_sentiment_of_plain_text(self):
        for text, label in [("excellent", "positive"), ("terrible", "negative"), ("", "neutral")]:
            with self.subTest(text=text):
                self.assertEqual(score_sentiment(text)["label"], label)

    @patch("backend.metrics.sentiment.TextBlob")
    def test_sentiment_classifies_before_rounding(self, blob):
        for polarity, label, score in [
            (-0.1004, "negative", -0.1),
            (-0.1, "neutral", -0.1),
            (0.1, "neutral", 0.1),
            (0.1004, "positive", 0.1),
            (0.5678, "positive", 0.568),
        ]:
            with self.subTest(polarity=polarity):
                blob.return_value.sentiment.polarity = polarity
                self.assertEqual(score_sentiment("sample"), {"label": label, "score": score})
