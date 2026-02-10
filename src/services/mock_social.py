"""
Mock Social Media Service
Simulates posting to Facebook, Instagram, Twitter with engagement tracking
"""
import random
import requests
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
try:
    from ..utils.llm_helper import get_llm
    from ..config.settings import settings
except ImportError:
    from src.utils.llm_helper import get_llm
    from src.config.settings import settings
import openai

# Setup logger
logger = logging.getLogger(__name__)


class Platform(Enum):
    """Social media platforms"""
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"


@dataclass
class MockSocialPost:
    """Represents a social media post"""
    id: str
    campaign_id: str
    platform: str
    content: str
    image_url: Optional[str]
    hashtags: List[str]
    posted_at: str
    impressions: int
    likes: int
    comments: int
    shares: int
    clicks: int
    engagement_rate: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class MockSocialComment:
    """Represents a comment on a social post"""
    id: str
    post_id: str
    author_name: str
    content: str
    sentiment: str  # positive, neutral, negative
    created_at: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


class MockSocialMediaService:
    """Simulates social media posting and engagement"""
    
    POSITIVE_COMMENTS = [
        "Love this! 😍",
        "Great deal! Thanks for sharing!",
        "Just ordered mine! 🎉",
        "This is amazing! 💯",
        "Can't wait to visit!",
        "Awesome! When does this start?",
        "Perfect timing! Just what I needed!",
        "Your store is the best! ❤️",
        "This looks great! 👍",
        "Definitely checking this out!"
    ]
    
    NEUTRAL_COMMENTS = [
        "What are the store hours?",
        "Is this available online?",
        "Do you ship?",
        "More info please?",
        "Interesting...",
        "How long is this offer valid?",
        "What colors do you have?",
        "Is this still available?",
        "Where is your location?",
        "Can I use this with other offers?"
    ]
    
    NEGATIVE_COMMENTS = [
        "Wish the prices were better",
        "Out of stock again? 😞",
        "Shipping takes too long",
        "Had a bad experience last time",
        "Too expensive",
        "Not interested",
        "Meh...",
        "Already have this",
        "Seen better elsewhere"
    ]
    
    COMMENT_AUTHORS = [
        "Sarah Johnson", "Mike Williams", "Emily Davis", "James Brown", "Jessica Miller",
        "David Wilson", "Ashley Taylor", "Chris Anderson", "Amanda Thomas", "Ryan Martinez",
        "Jennifer Lopez", "Kevin Garcia", "Laura Rodriguez", "Brian Lee", "Nicole White"
    ]
    
    def __init__(self):
        self.posts: Dict[str, MockSocialPost] = {}
        self.comments: Dict[str, List[MockSocialComment]] = {}  # post_id -> comments
        self.campaigns: Dict[str, List[str]] = {}  # campaign_id -> post_ids
        self._post_counter = 0
        self._comment_counter = 0
        self.campaign_images: Dict[str, Dict[str, str]] = {}  # campaign_id -> {platform: image_url}
    
    def generate_campaign_image(
        self,
        platform: str,
        campaign_context: Dict[str, Any]
    ) -> Optional[str]:
        """
        Generate AI image for social media post using DALL-E or gpt-image-1
        
        Args:
            platform: Social media platform (facebook, instagram, twitter)
            campaign_context: Campaign details for image generation
        
        Returns:
            Image URL or None if generation fails
        """
        print("=" * 80)
        print("🔍 IMAGE GENERATION DEBUG - START")
        print("=" * 80)
        
        try:
            # Extract campaign-specific details
            store_name = campaign_context.get("store_name", "retail store")
            store_type = campaign_context.get("store_type", "retail")
            campaign_type = campaign_context.get("campaign_type", "promotion")
            goal = campaign_context.get("goal", "attract customers")
            offers = campaign_context.get("offers", "")
            target_audience = campaign_context.get("target_audience", "customers")
            location = campaign_context.get("location", "")
            
            print(f"📋 Campaign Context:")
            print(f"   Platform: {platform}")
            print(f"   Store Name: {store_name}")
            print(f"   Store Type: {store_type}")
            print(f"   Campaign Type: {campaign_type}")
            print(f"   Goal: {goal}")
            print(f"   Location: {location}")
            print()
            
            # Configuration Check
            print("🔧 Configuration Check:")
            print(f"   DALLE_API_KEY exists: {bool(settings.openai.dalle_api_key)}")
            print(f"   DALLE_API_KEY length: {len(settings.openai.dalle_api_key) if settings.openai.dalle_api_key else 0}")
            print(f"   DALLE_API_ENDPOINT: {settings.openai.dalle_api_endpoint}")
            print(f"   DALLE_MODEL: {settings.openai.dalle_model}")
            print(f"   AZURE_API_KEY exists: {bool(settings.openai.azure_api_key)}")
            print(f"   AZURE_ENDPOINT: {settings.openai.azure_endpoint}")
            print(f"   USE_AZURE: {settings.openai.use_azure}")
            print(f"   STANDARD_API_KEY exists: {bool(settings.openai.api_key)}")
            print()
            
            # Build product-focused scene description (not store-focused)
            # Map store types to product categories
            product_category = store_type
            
            # Customize scene based on actual campaign content - PRODUCT FOCUSED
            if "acquisition" in campaign_type.lower() or "new customer" in goal.lower():
                scene = f"attractive {product_category} products being used by happy customers in lifestyle setting"
                theme = "inviting, energetic, and discovery-focused"
                mood = "excitement and curiosity"
            elif "retention" in campaign_type.lower() or "loyalty" in goal.lower():
                scene = f"premium {product_category} products showcased in elegant setting with satisfied customers"
                theme = "luxurious, exclusive, and rewarding"
                mood = "satisfaction and appreciation"
            elif "sale" in offers.lower() or "discount" in offers.lower() or "promotion" in campaign_type.lower():
                scene = f"eye-catching collection of {product_category} products with special offer highlights"
                theme = "energetic, value-focused, and compelling"
                mood = "excitement and urgency"
            elif "seasonal" in goal.lower() or "holiday" in goal.lower():
                scene = f"festive display of {product_category} products with seasonal decorations and happy people"
                theme = "seasonal, festive, and celebratory"
                mood = "joy and celebration"
            else:
                scene = f"beautiful {product_category} products in modern lifestyle context with people enjoying them"
                theme = "contemporary, appealing, and lifestyle-focused"
                mood = "comfort and satisfaction"
            
            # Add location context if provided
            location_context = f" for {location} market" if location else ""
            
            # Platform-specific style guidance
            platform_styles = {
                "facebook": "warm lifestyle photography with community feel, people using products naturally",
                "instagram": "aesthetically stunning with bold colors, high-fashion editorial quality, Instagram-worthy product showcase",
                "twitter": "dynamic candid moment with energy and movement, photojournalistic authenticity"
            }
            
            style = platform_styles.get(platform, "professional commercial photography")
            
            # Special handling for local advertising with custom prompt
            if platform == "local_advertising":
                image_prompt = f"""Create a professional, eye-catching sale banner poster design for physical advertising (newspapers, wall posters, bus stops).

Banner Type: Retail {product_category} store promotional sale banner

Main Visual Elements:

Product Photography:
- High-quality lifestyle photography showing {product_category} products in attractive arrangement
- Fashion items, accessories, or retail products displayed appealingly
- Products shown in use or beautifully arranged
- Bright, colorful, attention-grabbing imagery

Background Design:
- Bold, vibrant background colors (reds, oranges, blues for sale urgency)
- OR clean white/cream background for premium look
- Subtle patterns or geometric shapes for visual interest
- High contrast to make banner stand out on walls/newspapers

Layout Structure:
- Central product focus with surrounding promotional elements
- Professional advertising banner composition
- Clear visual hierarchy
- Space for text overlay areas (sale messaging, store name, offers)
- Borders or frames to define banner edges

Style & Mood:
- Commercial advertising aesthetic
- Promotional and engaging
- Attention-grabbing yet professional
- Print-ready quality for physical media
- Suitable for street marketing, newspaper ads, and wall posters

Advertising Format:
- Landscape or portrait poster layout
- Bold visual design that catches attention from distance
- Retail marketing banner style
- Suitable for outdoor advertising and print media

Quality Standards:
- High-resolution for large format printing
- Vibrant, saturated colors that print well
- Professional commercial photography
- Print-ready advertising quality
- Suitable for 24x36 inch posters or newspaper half-page ads

Do NOT include:
- No actual text, words, or letters (text will be added later)
- No people's faces (can include hands or partial body showing product use)
- No brand logos or store names
- No price tags or explicit pricing

Perfect for: Wall posters, newspaper ads, bus stop advertising, street banners, local marketing materials"""
            # Special handling for in-store events with custom realistic prompt
            elif platform == "instore_events":
                event_type = campaign_context.get("event_type", "shopping event")
                image_prompt = f"""Create a photorealistic image of a real in-store retail shopping event at a modern {product_category} store.

EVENT TYPE: {event_type}

Style & Environment:
- Real clothing store, boutique, or shopping mall interior
- Natural indoor lighting (warm or neutral tones)
- Clothing racks, hangers, folded clothes on shelves
- Sale boards and discount signs (no readable text)
- Seasonal collections on display
- Clean, modern retail interior design
- Realistic depth of field and natural camera angles

People & Activities:
- Diverse customers shopping, browsing clothes, or interacting
- Natural human poses and authentic expressions
- People holding garments or checking items
- Candid moments of shopping experience
- Casual, realistic behavior (not staged fashion poses)
- Multiple customers creating busy, active atmosphere
- Avoid runway looks or professional model poses

In-Store Elements:
- Product displays with clothing items
- Shopping bags being carried
- Fitting room areas visible
- Store fixtures and retail furniture
- Natural store traffic and customer flow
- Professional retail merchandising
- Point-of-sale or checkout areas in background

Composition Rules:
- Photojournalistic, documentary style photography
- Natural, candid angles (not overly staged)
- Lifestyle retail photography aesthetic
- Professional but authentic, real-world quality
- NO logos, NO brand names, NO readable text
- NO cartoon style, NO illustration, NO CGI look
- Focus on realism and authenticity

Atmosphere:
- Busy shopping experience with energy
- Welcoming and engaging retail environment
- Professional yet approachable feel
- Real store atmosphere, not artificial

Quality Standards:
- High-resolution photographic quality
- Natural color grading and lighting
- Professional retail photography standards
- Documentary-style authenticity
- Realistic, believable scene

Use Case: Marketing material showing authentic in-store shopping events, retail promotions, and customer experiences for product demonstrations and retail event promotion."""
            else:
                # Create highly detailed, product-focused DALL-E prompt for other platforms
                image_prompt = f"""Professional product photography for {product_category} marketing campaign{location_context}.

SCENE: {scene}
Campaign Focus: {goal}
Target Audience: {target_audience}

VISUAL STYLE: {style}
Atmosphere: {theme}
Emotional Tone: {mood}

MAIN FOCUS: {product_category} products (NOT stores or buildings)
Show products being:
- Used, worn, or enjoyed by people in real-life scenarios
- Displayed attractively in lifestyle context
- Featured as the hero/main subject of the image

ELEMENTS TO INCLUDE:
- {product_category} products as the primary focus and hero element
- People actively using, wearing, or enjoying the products
- Lifestyle setting that shows product benefits and usage
- Natural environment or contextual background (NOT retail stores)
- Diverse people (various ages, ethnicities) authentically engaged with products

VISUAL REQUIREMENTS:
- High-quality 4K commercial product photography
- Natural lighting with professional color grading
- Lifestyle photography aesthetic showing product in use
- Brand-appropriate composition with products as hero
- NO text, NO words, NO letters, NO price tags, NO signs
- NO store interiors, NO shopping carts, NO cash registers
- Pure photographic content focused on products and their lifestyle use

MOOD & FEELING: {mood}, aspirational lifestyle that makes viewers want to own and use these {product_category} products."""
            
            print(f"📝 Image Prompt Generated:")
            print(f"   Prompt length: {len(image_prompt)} characters")
            print(f"   First 150 chars: {image_prompt[:150]}...")
            print()
            
            print(f"🎨 Starting image generation for {platform}...")
            print(f"   Campaign: {campaign_type}")
            print(f"   Goal: {goal[:50]}...")
            print(f"   Store: {store_type}")
            print()
            
            # Try DALL-E 3 image generation with REST API
            try:
                # Priority 1: Use DALL-E REST API endpoint (configured in .env)
                if settings.openai.dalle_api_key and settings.openai.dalle_api_endpoint:
                    print(f"🚀 PATH 1: Using DALL-E 3 REST API (configured endpoint)...")
                    print(f"   Endpoint: {settings.openai.dalle_api_endpoint}")
                    print(f"   API Key (first 10 chars): {settings.openai.dalle_api_key[:10]}...")
                    print()
                    
                    # Prepare REST API request
                    headers = {
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {settings.openai.dalle_api_key}"
                    }
                    
                    # Check if it's Azure OpenAI endpoint (different format)
                    is_azure = "azure.com" in settings.openai.dalle_api_endpoint.lower()
                    if is_azure:
                        headers = {
                            "Content-Type": "application/json",
                            "api-key": settings.openai.dalle_api_key
                        }
                        print(f"   ✓ Detected Azure OpenAI endpoint format")
                        print(f"   ✓ Using 'api-key' header instead of 'Authorization'")
                    else:
                        print(f"   ✓ Using standard OpenAI endpoint format")
                        print(f"   ✓ Using 'Authorization: Bearer' header")
                    print()
                    
                    payload = {
                        "prompt": image_prompt,
                        "n": 1,
                        "size": "1024x1024"
                    }
                    
                    # Add model parameter if not Azure endpoint
                    if not is_azure:
                        payload["model"] = settings.openai.dalle_model
                        payload["quality"] = "standard"
                        print(f"   ✓ Added 'model' parameter: {settings.openai.dalle_model}")
                    else:
                        print(f"   ✓ Azure endpoint - model is in URL, not payload")
                    
                    print(f"📤 Request Payload:")
                    print(f"   Prompt length: {len(payload['prompt'])} chars")
                    print(f"   Size: {payload.get('size')}")
                    print(f"   N: {payload.get('n')}")
                    if 'model' in payload:
                        print(f"   Model: {payload.get('model')}")
                    print()
                    
                    try:
                        print(f"⏳ Making REST API call to DALL-E 3...")
                        print(f"   Timeout: 60 seconds")
                        response = requests.post(
                            settings.openai.dalle_api_endpoint,
                            headers=headers,
                            json=payload,
                            timeout=60
                        )
                        
                        print(f"📥 Response Received:")
                        print(f"   Status Code: {response.status_code}")
                        print(f"   Headers: {dict(response.headers)}")
                        print()
                        
                        if response.status_code == 200:
                            result = response.json()
                            print(f"✅ SUCCESS: API returned 200 OK")
                            print(f"   Response keys: {list(result.keys())}")
                            if 'data' in result and len(result['data']) > 0:
                                image_url = result["data"][0]["url"]
                                print(f"   Image URL: {image_url[:80]}...")
                                print(f"   ✅ Successfully generated image with DALL-E 3 (REST API)")
                                print("=" * 80)
                                return image_url
                            else:
                                print(f"   ❌ ERROR: No 'data' array in response")
                                print(f"   Full response: {result}")
                        elif response.status_code == 429:
                            # Rate limit exceeded - use stock images
                            try:
                                error_msg = response.json()
                            except:
                                error_msg = response.text
                            print(f"⚠️ RATE LIMIT: DALL-E 3 Rate Limit Reached (Status 429)")
                            print(f"   Error details: {error_msg}")
                            print(f"   💡 Azure pricing tier limit exceeded - falling back to stock images")
                            print(f"   📸 Using high-quality curated stock images instead...")
                            print("=" * 80)
                            return self._get_stock_image(platform, campaign_context)
                        elif response.status_code == 400:
                            # Bad request - likely content policy violation
                            try:
                                error_msg = response.json()
                            except:
                                error_msg = response.text
                            print(f"❌ BAD REQUEST (400): Content policy or request error")
                            print(f"   Full error response: {error_msg}")
                            print(f"   This could be:")
                            print(f"   - Content policy violation (prompt contains prohibited content)")
                            print(f"   - Request format error (missing/invalid parameters)")
                            print(f"   - Model deployment issues (model not available)")
                            print(f"   📸 Falling back to stock images...")
                            print("=" * 80)
                            return self._get_stock_image(platform, campaign_context)
                        elif response.status_code == 401:
                            # Authentication error
                            try:
                                error_msg = response.json()
                            except:
                                error_msg = response.text
                            print(f"❌ AUTHENTICATION ERROR (401): Invalid API key")
                            print(f"   Error: {error_msg}")
                            print(f"   Check your DALLE_API_KEY in .env file")
                            print(f"   📸 Falling back to stock images...")
                            print("=" * 80)
                            return self._get_stock_image(platform, campaign_context)
                        elif response.status_code == 404:
                            # Not found - wrong endpoint or model not deployed
                            try:
                                error_msg = response.json()
                            except:
                                error_msg = response.text
                            print(f"❌ NOT FOUND (404): Endpoint or model not found")
                            print(f"   Error: {error_msg}")
                            print(f"   Check your DALLE_API_ENDPOINT in .env file")
                            print(f"   Ensure DALL-E 3 model is deployed in your Azure resource")
                            print(f"   📸 Falling back to stock images...")
                            print("=" * 80)
                            return self._get_stock_image(platform, campaign_context)
                        else:
                            try:
                                error_msg = response.json()
                            except:
                                error_msg = response.text
                            print(f"❌ API ERROR (Status {response.status_code})")
                            print(f"   Full error response: {error_msg}")
                            print(f"   📸 Falling back to stock images...")
                            print("=" * 80)
                            return self._get_stock_image(platform, campaign_context)
                    except requests.exceptions.Timeout:
                        print(f"⏰ TIMEOUT ERROR: DALL-E 3 REST API timeout (60s exceeded)")
                        print(f"   The API took too long to respond")
                        print(f"   📸 Using stock images instead...")
                        print("=" * 80)
                        return self._get_stock_image(platform, campaign_context)
                    except requests.exceptions.ConnectionError as conn_err:
                        print(f"🔌 CONNECTION ERROR: Cannot connect to DALL-E API")
                        print(f"   Error: {str(conn_err)}")
                        print(f"   Check your internet connection and endpoint URL")
                        print(f"   📸 Using stock images instead...")
                        print("=" * 80)
                        return self._get_stock_image(platform, campaign_context)
                    except Exception as rest_error:
                        import traceback
                        print(f"❌ UNEXPECTED ERROR in REST API call:")
                        print(f"   Error type: {type(rest_error).__name__}")
                        print(f"   Error message: {str(rest_error)}")
                        print(f"   Traceback:")
                        traceback.print_exc()
                        print(f"   📸 Using stock images instead...")
                        print("=" * 80)
                        return self._get_stock_image(platform, campaign_context)
                
                # Priority 2: Try Azure OpenAI SDK
                elif settings.openai.use_azure and settings.openai.azure_api_key:
                    print(f"🚀 PATH 2: Using Azure OpenAI SDK for image generation...")
                    print(f"   Azure Endpoint: {settings.openai.azure_endpoint}")
                    print(f"   API Version: {settings.openai.azure_api_version}")
                    print(f"   Azure API Key exists: Yes (length: {len(settings.openai.azure_api_key)})")
                    print(f"   Azure API Key (first 10 chars): {settings.openai.azure_api_key[:10]}...")
                    print(f"   Prompt length: {len(image_prompt)} characters")
                    print(f"   Prompt preview: {image_prompt[:150]}...")
                    print()
                    
                    # Create Azure OpenAI client
                    from openai import AzureOpenAI
                    try:
                        client = AzureOpenAI(
                            api_key=settings.openai.azure_api_key,
                            api_version=settings.openai.azure_api_version,
                            azure_endpoint=settings.openai.azure_endpoint
                        )
                        print(f"   ✓ Azure OpenAI client created successfully")
                        print()
                    except Exception as client_error:
                        import traceback
                        print(f"   ❌ Failed to create Azure OpenAI client:")
                        print(f"   Error type: {type(client_error).__name__}")
                        print(f"   Error message: {str(client_error)}")
                        traceback.print_exc()
                        print(f"   📸 Using stock images instead...")
                        print("=" * 80)
                        return self._get_stock_image(platform, campaign_context)
                    
                    # Try GPT-image-1 model (as requested by user)
                    try:
                        print(f"   🔹 Attempting GPT-image-1 with Azure OpenAI...")
                        print(f"      Model: gpt-image-1")
                        print(f"      Size: 1024x1024")
                        response = client.images.generate(
                            model="gpt-image-1",
                            prompt=image_prompt,
                            size="1024x1024",
                            n=1
                        )
                        image_url = response.data[0].url
                        print(f"      ✅ SUCCESS! Generated image URL: {image_url[:80]}...")
                        print("=" * 80)
                        return image_url
                    except Exception as gpt_img_error:
                        import traceback
                        error_type = type(gpt_img_error).__name__
                        error_msg = str(gpt_img_error)
                        print(f"      ❌ GPT-image-1 (Azure) failed!")
                        print(f"      Error type: {error_type}")
                        print(f"      Full error message: {error_msg}")
                        
                        # Check for specific error types
                        if "content_policy_violation" in error_msg.lower() or "responsible" in error_msg.lower():
                            print(f"      🚨 CONTENT POLICY VIOLATION DETECTED!")
                            print(f"      Prompt that failed: {image_prompt}")
                        elif "rate_limit" in error_msg.lower() or "429" in error_msg:
                            print(f"      ⏱️ RATE LIMIT EXCEEDED")
                        elif "NotFoundError" in error_type or "404" in error_msg:
                            print(f"      🔍 MODEL NOT FOUND")
                            print(f"      The gpt-image-1 model may not be deployed in your Azure region")
                        elif "AuthenticationError" in error_type or "401" in error_msg:
                            print(f"      🔑 AUTHENTICATION ERROR")
                            print(f"      Check your Azure API key")
                        
                        traceback.print_exc()
                        print()
                        
                        # Try DALL-E 3 with Azure as fallback
                        try:
                            print(f"   🔹 Attempting DALL-E 3 with Azure OpenAI...")
                            print(f"      Model: dall-e-3")
                            print(f"      Size: 1024x1024")
                            print(f"      Quality: standard")
                            response = client.images.generate(
                                model="dall-e-3",
                                prompt=image_prompt,
                                size="1024x1024",
                                quality="standard",
                                n=1
                            )
                            image_url = response.data[0].url
                            print(f"      ✅ SUCCESS! Generated image URL: {image_url[:80]}...")
                            print("=" * 80)
                            return image_url
                        except Exception as dalle_azure_error:
                            import traceback
                            error_type = type(dalle_azure_error).__name__
                            error_msg = str(dalle_azure_error)
                            print(f"      ❌ DALL-E 3 (Azure) failed!")
                            print(f"      Error type: {error_type}")
                            print(f"      Full error message: {error_msg}")
                            
                            # Check for specific error types
                            if "content_policy_violation" in error_msg.lower() or "responsible" in error_msg.lower():
                                print(f"      🚨 CONTENT POLICY VIOLATION DETECTED!")
                                print(f"      Prompt that failed: {image_prompt}")
                            elif "rate_limit" in error_msg.lower() or "429" in error_msg:
                                print(f"      ⏱️ RATE LIMIT EXCEEDED")
                            elif "NotFoundError" in error_type or "404" in error_msg:
                                print(f"      🔍 MODEL NOT FOUND OR NOT DEPLOYED")
                                print(f"      Check if dall-e-3 is deployed in your Azure OpenAI resource")
                            elif "AuthenticationError" in error_type or "401" in error_msg:
                                print(f"      🔑 AUTHENTICATION ERROR")
                                print(f"      Check your Azure API key and endpoint")
                            
                            traceback.print_exc()
                            print(f"      📸 Azure OpenAI image generation not available")
                            print(f"      📸 Using high-quality curated stock images...")
                            print("=" * 80)
                            return self._get_stock_image(platform, campaign_context)
                
                # Try standard OpenAI if Azure not configured
                elif settings.openai.api_key:
                    print(f"🚀 PATH 3: Using standard OpenAI for image generation...")
                    print(f"   API Key exists: Yes (length: {len(settings.openai.api_key)})")
                    print(f"   API Key (first 10 chars): {settings.openai.api_key[:10]}...")
                    print(f"   Prompt length: {len(image_prompt)} characters")
                    print(f"   Prompt preview: {image_prompt[:150]}...")
                    print()
                    
                    try:
                        client = openai.OpenAI(api_key=settings.openai.api_key)
                        
                        # Try DALL-E 3 first (best quality)
                        print(f"   🔹 Attempting DALL-E 3...")
                        print(f"      Model: dall-e-3")
                        print(f"      Size: 1024x1024")
                        print(f"      Quality: standard")
                        
                        try:
                            response = client.images.generate(
                                model="dall-e-3",
                                prompt=image_prompt,
                                size="1024x1024",
                                quality="standard",
                                n=1
                            )
                            image_url = response.data[0].url
                            print(f"      ✅ SUCCESS! Generated image URL: {image_url[:80]}...")
                            print("=" * 80)
                            return image_url
                        except Exception as dalle_error:
                            import traceback
                            error_type = type(dalle_error).__name__
                            error_msg = str(dalle_error)
                            print(f"      ❌ DALL-E 3 failed!")
                            print(f"      Error type: {error_type}")
                            print(f"      Full error message: {error_msg}")
                            
                            # Check for specific error types
                            if "content_policy_violation" in error_msg.lower() or "responsible" in error_msg.lower():
                                print(f"      🚨 CONTENT POLICY VIOLATION DETECTED!")
                                print(f"      This means the prompt violates OpenAI's content policy.")
                                print(f"      Prompt that failed: {image_prompt}")
                                print(f"      Suggestion: Simplify prompt, remove brand names, text requests, or specific people")
                            elif "rate_limit" in error_msg.lower() or "429" in error_msg:
                                print(f"      ⏱️ RATE LIMIT EXCEEDED")
                                print(f"      Wait a moment before trying again or upgrade your OpenAI plan")
                            elif "invalid" in error_msg.lower() and "key" in error_msg.lower():
                                print(f"      🔑 INVALID API KEY")
                                print(f"      Check your OpenAI API key configuration")
                            
                            traceback.print_exc()
                            print()
                            
                            # Try gpt-image-1 as fallback
                            try:
                                print(f"   🔹 Attempting gpt-image-1 fallback...")
                                response = client.images.generate(
                                    model="gpt-image-1",
                                    prompt=image_prompt,
                                    size="1024x1024",
                                    n=1
                                )
                                image_url = response.data[0].url
                                print(f"      ✅ Successfully generated image with gpt-image-1")
                                print("=" * 80)
                                return image_url
                            except Exception as gpt_img_error:
                                print(f"      ❌ gpt-image-1 failed: {str(gpt_img_error)}")
                                traceback.print_exc()
                                print()
                                
                                # Try DALL-E 2 as last resort
                                try:
                                    print(f"   🔹 Attempting DALL-E 2 fallback...")
                                    dalle2_prompt = image_prompt[:1000]  # DALL-E 2 has shorter prompt limit
                                    print(f"      Truncated prompt to 1000 chars for DALL-E 2: {dalle2_prompt[:100]}...")
                                    response = client.images.generate(
                                        model="dall-e-2",
                                        prompt=dalle2_prompt,
                                        size="1024x1024",
                                        n=1
                                    )
                                    image_url = response.data[0].url
                                    print(f"      ✅ Successfully generated image with DALL-E 2")
                                    print("=" * 80)
                                    return image_url
                                except Exception as dalle2_error:
                                    print(f"      ❌ DALL-E 2 failed: {str(dalle2_error)}")
                                    traceback.print_exc()
                                    raise dalle2_error
                    except Exception as client_error:
                        import traceback
                        print(f"   ❌ Failed to create OpenAI client or all models failed")
                        print(f"   Error: {str(client_error)}")
                        traceback.print_exc()
                        raise client_error
                else:
                    print(f"   ⚠️ No OpenAI API key found")
                    print(f"   📸 Using high-quality curated stock images...")
                    return self._get_stock_image(platform, campaign_context)
                    
            except Exception as api_error:
                print(f"   ❌ All image generation models failed, using stock images")
                return self._get_stock_image(platform, campaign_context)
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Image generation error for {platform}: {error_msg}")
            
            # Return high-quality stock images instead of text placeholders
            return self._get_stock_image(platform, campaign_context)
    
    def _get_stock_image(self, platform: str, campaign_context: Dict[str, Any]) -> str:
        """Get a high-quality stock image URL as fallback - RANDOMIZED for variety"""
        import hashlib
        import time
        
        store_type = campaign_context.get("store_type", "retail").lower()
        campaign_type = campaign_context.get("campaign_type", "").lower()
        goal = campaign_context.get("goal", "")
        offers = campaign_context.get("offers", "")
        
        # Determine the best image category based on context
        if "clothing" in store_type or "fashion" in store_type or "apparel" in store_type:
            category = "fashion"
            image_pool = [1, 15, 16, 21, 24, 27, 33, 40, 48, 49, 52, 56, 60, 64, 65, 82, 91]
        elif "food" in store_type or "grocery" in store_type or "restaurant" in store_type:
            category = "food"
            image_pool = [2, 10, 30, 42, 51, 59, 70, 96, 162, 163, 225, 292, 326, 431, 436]
        elif "electronics" in store_type or "tech" in store_type:
            category = "technology"
            image_pool = [0, 3, 20, 77, 119, 152, 180, 249, 250, 326, 367, 487]
        elif "beauty" in store_type or "cosmetic" in store_type:
            category = "beauty"
            image_pool = [8, 26, 36, 47, 54, 61, 63, 103, 177, 200, 240, 314, 349]
        elif "home" in store_type or "furniture" in store_type:
            category = "home"
            image_pool = [7, 14, 17, 19, 101, 106, 112, 152, 175, 181, 398, 447, 502]
        else:
            category = "retail"
            image_pool = [1, 2, 3, 10, 15, 20, 30, 42, 48, 52, 56, 60, 70, 82, 91, 96]
        
        # Create a unique seed based on campaign details + timestamp to ensure variation
        seed_string = f"{platform}{store_type}{campaign_type}{goal}{offers}{time.time()}"
        seed_hash = hashlib.md5(seed_string.encode()).hexdigest()
        seed_number = int(seed_hash[:8], 16)
        
        # Select an image ID from the pool based on the seed
        image_id = image_pool[seed_number % len(image_pool)]
        
        print(f"   📸 Selected image ID: {image_id} from {category} category ({len(image_pool)} options)")
        
        # Return social media sized image (600x400 - perfect for posts)
        return f"https://picsum.photos/id/{image_id}/600/400"
    
    def create_post(
        self,
        platform: str,
        content: str,
        campaign_id: str,
        image_url: Optional[str] = None,
        hashtags: Optional[List[str]] = None
    ) -> MockSocialPost:
        """
        Create a social media post
        
        Args:
            platform: Social media platform (facebook, instagram, twitter)
            content: Post content/caption
            campaign_id: Associated campaign ID
            image_url: Optional image URL
            hashtags: Optional list of hashtags
        
        Returns:
            MockSocialPost object
        """
        self._post_counter += 1
        post_id = f"{platform.upper()}{self._post_counter:06d}"
        
        # Generate realistic engagement based on platform
        if platform == "facebook":
            base_impressions = random.randint(1000, 5000)
            engagement_multiplier = 0.05  # 5% engagement rate
        elif platform == "instagram":
            base_impressions = random.randint(2000, 8000)
            engagement_multiplier = 0.08  # 8% engagement rate
        else:  # twitter
            base_impressions = random.randint(500, 3000)
            engagement_multiplier = 0.03  # 3% engagement rate
        
        impressions = base_impressions
        total_engagements = int(impressions * engagement_multiplier)
        
        # Distribute engagements
        likes = int(total_engagements * random.uniform(0.6, 0.75))
        comments_count = int(total_engagements * random.uniform(0.05, 0.15))
        shares = int(total_engagements * random.uniform(0.05, 0.15))
        clicks = int(total_engagements * random.uniform(0.10, 0.25))
        
        engagement_rate = round((likes + comments_count + shares) / impressions * 100, 2)
        
        post = MockSocialPost(
            id=post_id,
            campaign_id=campaign_id,
            platform=platform,
            content=content,
            image_url=image_url,
            hashtags=hashtags or [],
            posted_at=datetime.now().isoformat(),
            impressions=impressions,
            likes=likes,
            comments=comments_count,
            shares=shares,
            clicks=clicks,
            engagement_rate=engagement_rate
        )
        
        self.posts[post_id] = post
        
        # Track by campaign
        if campaign_id not in self.campaigns:
            self.campaigns[campaign_id] = []
        self.campaigns[campaign_id].append(post_id)
        
        # Generate some mock comments
        self._generate_comments(post_id, comments_count)
        
        return post
    
    def _generate_comments(self, post_id: str, count: int):
        """Generate mock comments for a post"""
        self.comments[post_id] = []
        
        for _ in range(count):
            self._comment_counter += 1
            comment_id = f"COMMENT{self._comment_counter:06d}"
            
            # Random sentiment distribution: 60% positive, 30% neutral, 10% negative
            sentiment_choice = random.random()
            if sentiment_choice < 0.6:
                sentiment = "positive"
                content = random.choice(self.POSITIVE_COMMENTS)
            elif sentiment_choice < 0.9:
                sentiment = "neutral"
                content = random.choice(self.NEUTRAL_COMMENTS)
            else:
                sentiment = "negative"
                content = random.choice(self.NEGATIVE_COMMENTS)
            
            comment = MockSocialComment(
                id=comment_id,
                post_id=post_id,
                author_name=random.choice(self.COMMENT_AUTHORS),
                content=content,
                sentiment=sentiment,
                created_at=datetime.now().isoformat()
            )
            
            self.comments[post_id].append(comment)
    
    def get_post(self, post_id: str) -> Optional[MockSocialPost]:
        """Get post by ID"""
        return self.posts.get(post_id)
    
    def get_post_comments(self, post_id: str) -> List[MockSocialComment]:
        """Get comments for a post"""
        return self.comments.get(post_id, [])
    
    def get_campaign_posts(self, campaign_id: str) -> List[MockSocialPost]:
        """Get all posts for a campaign"""
        post_ids = self.campaigns.get(campaign_id, [])
        return [self.posts[pid] for pid in post_ids if pid in self.posts]
    
    def get_campaign_stats(self, campaign_id: str) -> Dict[str, Any]:
        """Get campaign social media statistics"""
        posts = self.get_campaign_posts(campaign_id)
        
        if not posts:
            return {
                "total_posts": 0,
                "total_impressions": 0,
                "total_likes": 0,
                "total_comments": 0,
                "total_shares": 0,
                "total_clicks": 0,
                "avg_engagement_rate": 0.0,
                "by_platform": {}
            }
        
        total_impressions = sum(p.impressions for p in posts)
        total_likes = sum(p.likes for p in posts)
        total_comments = sum(p.comments for p in posts)
        total_shares = sum(p.shares for p in posts)
        total_clicks = sum(p.clicks for p in posts)
        avg_engagement = round(sum(p.engagement_rate for p in posts) / len(posts), 2)
        
        # Stats by platform
        by_platform = {}
        for platform in ["facebook", "instagram", "twitter"]:
            platform_posts = [p for p in posts if p.platform == platform]
            if platform_posts:
                by_platform[platform] = {
                    "posts": len(platform_posts),
                    "impressions": sum(p.impressions for p in platform_posts),
                    "engagement_rate": round(
                        sum(p.engagement_rate for p in platform_posts) / len(platform_posts), 2
                    )
                }
        
        return {
            "total_posts": len(posts),
            "total_impressions": total_impressions,
            "total_likes": total_likes,
            "total_comments": total_comments,
            "total_shares": total_shares,
            "total_clicks": total_clicks,
            "avg_engagement_rate": avg_engagement,
            "by_platform": by_platform
        }
    
    def get_all_posts(self) -> List[MockSocialPost]:
        """Get all posts"""
        return list(self.posts.values())
    
    def update_post_image(self, post_id: str, image_url: str) -> bool:
        """Update the image URL for a specific post"""
        if post_id in self.posts:
            self.posts[post_id].image_url = image_url
            return True
        return False
    
    def get_recent_posts(self, limit: int = 50) -> List[MockSocialPost]:
        """Get most recent posts"""
        return sorted(
            self.posts.values(),
            key=lambda p: p.posted_at,
            reverse=True
        )[:limit]
    
    def get_sentiment_analysis(self, campaign_id: str) -> Dict[str, Any]:
        """Analyze sentiment of comments for a campaign"""
        posts = self.get_campaign_posts(campaign_id)
        all_comments = []
        
        for post in posts:
            all_comments.extend(self.get_post_comments(post.id))
        
        if not all_comments:
            return {
                "total_comments": 0,
                "positive": 0,
                "neutral": 0,
                "negative": 0,
                "positive_percent": 0.0,
                "negative_percent": 0.0
            }
        
        positive = len([c for c in all_comments if c.sentiment == "positive"])
        neutral = len([c for c in all_comments if c.sentiment == "neutral"])
        negative = len([c for c in all_comments if c.sentiment == "negative"])
        total = len(all_comments)
        
        return {
            "total_comments": total,
            "positive": positive,
            "neutral": neutral,
            "negative": negative,
            "positive_percent": round(positive / total * 100, 2),
            "negative_percent": round(negative / total * 100, 2)
        }
