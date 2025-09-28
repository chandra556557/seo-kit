# LLM API Key Setup Guide

## Overview

The content generation system supports multiple AI/LLM providers for generating high-quality SEO content. This guide explains how to set up API keys and configure the system.

## Current Implementation Status

✅ **System is functional WITHOUT API keys** - Uses intelligent mock content generation
✅ **Environment variable support** - Ready for API key configuration
✅ **Multiple provider support** - OpenAI, Claude, and extensible for others
✅ **Graceful fallback** - Falls back to mock generation if API keys are not available

## Do You Need LLM API Keys?

### **Short Answer: No, but recommended for production**

The system works in two modes:

### 1. **Mock Mode (Default - No API Keys Required)**
- ✅ Generates realistic, SEO-optimized content
- ✅ Includes proper structure, keywords, and meta descriptions
- ✅ Provides SEO scoring and suggestions
- ✅ Perfect for development and testing
- ⚠️ Content is template-based, not truly AI-generated

### 2. **AI Mode (API Keys Required)**
- 🚀 True AI-generated content using OpenAI GPT or Claude
- 🚀 More creative and varied content
- 🚀 Better context understanding
- 🚀 Production-ready quality
- 💰 Requires paid API subscriptions

## Supported AI Providers

### 1. OpenAI (Recommended)
- **Models**: GPT-4, GPT-3.5-turbo
- **Cost**: ~$0.002-0.06 per 1K tokens
- **Setup**: https://platform.openai.com/api-keys
- **Environment Variable**: `OPENAI_API_KEY`

### 2. Anthropic Claude
- **Models**: Claude-3, Claude-2
- **Cost**: Competitive pricing
- **Setup**: https://console.anthropic.com/
- **Environment Variable**: `CLAUDE_API_KEY`

## Setup Instructions

### Step 1: Create Environment File

Create a `.env` file in the backend directory:

```bash
# Copy the example file
cp .env.example .env
```

### Step 2: Add Your API Keys

Edit the `.env` file:

```bash
# AI/LLM API Keys for Content Generation
OPENAI_API_KEY=sk-your-openai-api-key-here
CLAUDE_API_KEY=your-claude-api-key-here

# SEO API Keys (optional but recommended)
SEMRUSH_API_KEY=your_semrush_api_key_here
AHREFS_API_KEY=your_ahrefs_api_key_here
```

### Step 3: Restart the Backend

```bash
# Stop the current backend (Ctrl+C)
# Then restart
python app.py
```

## Testing the Setup

### Test Content Generation API

```bash
curl -X POST http://127.0.0.1:5000/api/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "content_type": "blog_post",
    "topic": "AI content generation",
    "target_keywords": ["AI", "content", "generation"],
    "tone": "professional",
    "language": "en",
    "word_count": 500
  }'
```

### Expected Response

```json
{
  "success": true,
  "content_id": "unique-id",
  "content": "AI-generated or mock content...",
  "title": "Generated title",
  "meta_description": "Generated meta description",
  "seo_analysis": {
    "overall_score": 85,
    "suggestions": ["..."]
  }
}
```

## Cost Considerations

### OpenAI Pricing (Approximate)
- **500-word blog post**: ~$0.01-0.05
- **1000 posts/month**: ~$10-50
- **Enterprise usage**: Consider GPT-4 for quality vs GPT-3.5 for cost

### Claude Pricing
- Similar to OpenAI
- Often better for longer content
- Good alternative if OpenAI is unavailable

## Security Best Practices

1. **Never commit API keys to version control**
   ```bash
   # .env is already in .gitignore
   echo ".env" >> .gitignore
   ```

2. **Use environment variables in production**
   ```bash
   # Set in your deployment environment
   export OPENAI_API_KEY="your-key"
   ```

3. **Monitor API usage and set limits**
   - Set monthly spending limits in provider dashboards
   - Monitor usage patterns

4. **Rotate keys regularly**
   - Generate new keys monthly
   - Revoke old keys immediately

## Troubleshooting

### Common Issues

1. **"Mock content generated" in response**
   - ✅ Normal behavior when no API keys are set
   - Add API keys to `.env` file for AI generation

2. **"Invalid API key" errors**
   - Check API key format and validity
   - Ensure environment variables are loaded
   - Restart the backend after adding keys

3. **Rate limiting errors**
   - Implement request throttling
   - Consider upgrading API plan
   - Add retry logic with exponential backoff

### Debug Mode

Enable debug logging to see API key status:

```python
# In ai_content_service.py
print(f"OpenAI API Key loaded: {bool(self.openai_api_key)}")
print(f"Claude API Key loaded: {bool(self.claude_api_key)}")
```

## Recommendations

### For Development
- ✅ **Use mock mode** - No API keys needed
- ✅ **Test all features** - Full functionality available
- ✅ **Focus on integration** - Perfect for frontend development

### For Production
- 🚀 **Add OpenAI API key** - Best content quality
- 🚀 **Set usage limits** - Control costs
- 🚀 **Monitor performance** - Track generation success rates
- 🚀 **Implement caching** - Reduce API calls for similar requests

### For Enterprise
- 🏢 **Multiple provider setup** - Redundancy and failover
- 🏢 **Custom fine-tuned models** - Brand-specific content
- 🏢 **Advanced monitoring** - Usage analytics and optimization

## Conclusion

**The system is production-ready without API keys**, using intelligent mock generation. Adding LLM API keys enhances content quality but is not required for functionality.

**Recommendation**: Start without API keys, add them when you need true AI generation for production content.