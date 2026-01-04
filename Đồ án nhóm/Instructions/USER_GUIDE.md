# 📖 Sentiview AI - User Guide

## Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Features Overview](#features-overview)
4. [Dashboard](#dashboard)
5. [Sentiment Analysis](#sentiment-analysis)
6. [Chatbot](#chatbot)
7. [Platform Management](#platform-management)
8. [Reports & Analytics](#reports--analytics)
9. [API Usage](#api-usage)
10. [Troubleshooting](#troubleshooting)

## Introduction

Sentiview AI is a comprehensive platform for analyzing customer sentiment and complaints in Vietnamese text. It provides real-time sentiment analysis, topic modeling, automated responses, and multi-platform data collection.

## Getting Started

### Accessing the Platform

1. Open your web browser
2. Navigate to `http://localhost:3000` (development) or your production URL
3. You'll see the home page with navigation menu

### First Steps

1. **Check System Status**: Visit the Home page to see model availability
2. **Configure Settings**: Go to Settings to set up API keys and preferences
3. **Start Analyzing**: Use the Predict page for single text analysis

## Features Overview

### 🎯 Core Features

- **Sentiment Analysis**: Analyze positive/negative sentiment in Vietnamese text
- **Topic Modeling**: Discover main topics in large text collections
- **Keyword Extraction**: Extract important keywords from text
- **Text Summarization**: Generate concise summaries
- **Urgency Scoring**: Identify urgent complaints automatically
- **Hate Speech Detection**: Detect harmful content
- **Sarcasm Detection**: Identify sarcastic comments

### 🤖 AI Features

- **Chatbot**: AI-powered conversational assistant
- **RAG Search**: Context-aware information retrieval
- **Multi-model Support**: PhoBERT, BiLSTM, TF-IDF models

### 🌐 Platform Integration

- **Facebook Crawler**: Collect posts and comments
- **Shopee Crawler**: Gather product reviews
- **TikTok Crawler**: Extract video comments

## Dashboard

The Dashboard provides an overview of your sentiment analysis data.

### Key Metrics

- **Total Complaints**: Total number of analyzed texts
- **Positive/Negative**: Sentiment distribution
- **Urgent Cases**: Complaints requiring immediate attention

### Charts

- **Sentiment Distribution**: Pie chart showing sentiment breakdown
- **Urgency Levels**: Distribution of urgency scores
- **Time Trends**: Line chart showing sentiment over time

### Filtering

Use the time range selector to view data for:
- Last 7 days
- Last 30 days
- Last 90 days

## Sentiment Analysis

### Single Text Analysis

1. Go to **Predict** page
2. Enter or paste Vietnamese text
3. Click **Analyze**
4. View results:
   - Sentiment label (Positive/Negative)
   - Confidence score
   - Summary
   - Suggested reply
   - Keywords
   - Urgency score

### Batch Analysis

1. Go to **Batch** page
2. Upload CSV file with text column
3. Select the text column
4. Click **Classify**
5. Download results with predictions

### Model Selection

Choose between:
- **PhoBERT**: Most accurate, slower
- **BiLSTM**: Balanced performance
- **Sklearn**: Fastest, lightweight

## Chatbot

The AI Chatbot helps you:
- Search through past complaints
- Get insights about sentiment trends
- Ask questions about your data

### Using the Chatbot

1. Go to **Chatbot** page
2. Type your question in Vietnamese or English
3. Press Enter or click Send
4. View AI response with sources

### Example Questions

- "Khiếu nại gần đây nhất là gì?"
- "Phân tích cảm xúc của khách hàng tháng này"
- "Tìm kiếm khiếu nại về sản phẩm X"

## Platform Management

### Setting Up Crawlers

1. Go to **Platforms** page
2. Select platform (Facebook/Shopee/TikTok)
3. Enter search query or product ID
4. Set limit (number of items)
5. Click **Start Crawl**

### Platform-Specific Setup

#### Facebook
- Requires Facebook Graph API access token
- Can crawl posts, comments from pages/groups
- Set `FACEBOOK_ACCESS_TOKEN` in Settings

#### Shopee
- Can search by product name or use product ID
- Collects product reviews and ratings
- No API key required (uses public API)

#### TikTok
- Requires official TikTok API access
- Can crawl video comments and captions
- Contact TikTok for API partnership

### Monitoring Crawl Jobs

- View job status in the job history table
- Check job ID for tracking
- Jobs run in background via Redis queue

## Reports & Analytics

### Generating Reports

1. Go to **Report** page
2. Upload analyzed CSV file
3. View:
   - Sentiment by domain/industry
   - Sentiment by product
   - Time-based trends
4. Download report as CSV

### Email Reports

1. In Report page, expand "Send Report"
2. Enter recipient email
3. Customize subject and body
4. Attach CSV file
5. Click **Send Email**

## API Usage

### Getting API Key

1. Go to **Settings** page
2. Generate or view API key
3. Copy to use in API requests

### Making API Calls

#### Using cURL
```bash
curl -X POST http://localhost:8000/sentiment \
  -H "x-api-key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"text": "Sản phẩm rất tốt"}'
```

#### Using Python
```python
import requests

headers = {"x-api-key": "your-api-key"}
data = {"text": "Sản phẩm rất tốt"}
response = requests.post(
    "http://localhost:8000/sentiment",
    headers=headers,
    json=data
)
print(response.json())
```

#### Using JavaScript
```javascript
fetch('http://localhost:8000/sentiment', {
  method: 'POST',
  headers: {
    'x-api-key': 'your-api-key',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({text: 'Sản phẩm rất tốt'})
})
.then(res => res.json())
.then(data => console.log(data));
```

### API Documentation

Visit `/docs` endpoint for interactive Swagger documentation:
```
http://localhost:8000/docs
```

## Troubleshooting

### Common Issues

#### "Model not available"
- Check if model files exist in `AI_models/outputs/`
- Verify file permissions
- Check system status on Home page

#### "API key invalid"
- Verify API key in Settings
- Check header name: `x-api-key`
- Ensure no extra spaces

#### "Crawl job failed"
- Check platform API credentials
- Verify network connectivity
- Review job status in Platforms page

#### "Database error"
- Verify database connection
- Check DATABASE_URL in Settings
- Ensure database is running

### Getting Help

- Check API documentation: `/docs`
- Review deployment guide
- Check system logs
- Contact support: support@sentiview.ai

## Best Practices

### Text Input
- Provide complete sentences
- Include context when possible
- Avoid very short texts (< 4 words)

### Batch Processing
- Use CSV format
- Ensure text column is properly formatted
- Limit batch size to 1000 items for best performance

### API Usage
- Implement rate limiting in your client
- Cache results when possible
- Use lightweight models for high-volume requests

### Data Management
- Regularly export and backup data
- Clean up old crawl jobs
- Monitor system resources

## Keyboard Shortcuts

- `Ctrl/Cmd + K`: Focus search (where applicable)
- `Enter`: Send message (Chatbot)
- `Esc`: Close modals

## Tips & Tricks

1. **Combine Models**: Use PhoBERT for accuracy, Sklearn for speed
2. **Batch Processing**: Process large datasets in batches
3. **Use Filters**: Filter dashboard by time range for better insights
4. **Export Data**: Regularly export reports for offline analysis
5. **Monitor Trends**: Check time trends to identify patterns

