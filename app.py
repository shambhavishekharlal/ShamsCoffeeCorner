import os
import json
import re
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv(".env")
load_dotenv(".env.local")

# Initialize Gemini Client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
gemini_client = None

if GEMINI_API_KEY:
    try:
        from google import genai
        gemini_client = genai.Client(api_key=GEMINI_API_KEY)
        print("✓ Google Gemini Client initialized successfully with API Key")
    except Exception as e:
        print(f"Warning: Could not initialize Gemini client: {e}")

GEMINI_MODEL = "gemini-2.5-flash"

app = FastAPI(
    title="The Café Companion",
    description="Smarter café experience powered by Google Gemini AI and Python FastAPI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- DATA MODELS ----------------- #

class Customization(BaseModel):
    milk: Optional[str] = None
    sweetness: Optional[str] = None
    ice: Optional[str] = None
    size: Optional[str] = "regular"
    extraNotes: Optional[str] = None

class OrderItemModel(BaseModel):
    id: Optional[str] = None
    menuItemId: str
    name: str
    price: float
    quantity: int = 1
    customization: Optional[Customization] = None

class OrderCreate(BaseModel):
    customerName: str
    tableNumber: str
    items: List[OrderItemModel]
    priorityNotes: Optional[str] = None

class OrderStatusUpdate(BaseModel):
    status: str

class ChatRequest(BaseModel):
    messages: List[Dict[str, Any]]
    currentCart: Optional[List[Dict[str, Any]]] = []

class RecommendRequest(BaseModel):
    mood: Optional[str] = "any"
    activity: Optional[str] = "relaxing"
    dietary: Optional[str] = "none"

class SentimentRequest(BaseModel):
    feedbacks: Optional[List[Dict[str, Any]]] = []
    queueLength: Optional[int] = 0

class ConnectRequest(BaseModel):
    userProfile: Dict[str, Any]
    otherMember: Dict[str, Any]

class CommunityMemberCreate(BaseModel):
    name: str
    tableNumber: str
    workingOn: str
    interests: List[str]
    openToChat: Optional[bool] = True

class FeedbackCreate(BaseModel):
    rating: int
    vibe: str
    temperatureComment: Optional[str] = None
    musicVolume: Optional[str] = None
    comment: Optional[str] = None

# ----------------- MENU DATA ----------------- #

CAFE_MENU = [
    {
        "id": "flat-white",
        "name": "Velvet Flat White",
        "category": "coffee",
        "price": 4.75,
        "description": "Double ristretto espresso shots topped with velvety microfoam steamed whole or oat milk.",
        "prepTimeMinutes": 3,
        "calories": 140,
        "tags": ["espresso", "popular", "focus", "caffeine-high"],
        "moods": ["focus", "morning-boost"],
        "image": "☕"
    },
    {
        "id": "pistachio-latte",
        "name": "Pistachio Praline Latte",
        "category": "coffee",
        "price": 5.50,
        "description": "Espresso with house-made roasted pistachio syrup, choice of milk, and crushed praline crumble.",
        "prepTimeMinutes": 4,
        "calories": 220,
        "tags": ["signature", "sweet", "dairy-free-opt"],
        "moods": ["sweet", "chill"],
        "image": "🥜"
    },
    {
        "id": "cold-brew-foam",
        "name": "Salted Caramel Foam Cold Brew",
        "category": "coffee",
        "price": 5.25,
        "description": "18-hour steeped single-origin Ethiopian cold brew crowned with fluffy salted caramel cream foam.",
        "prepTimeMinutes": 2,
        "calories": 110,
        "tags": ["cold", "popular", "caffeine-high"],
        "moods": ["focus", "refresh", "afternoon-pick-me-up"],
        "image": "🧊"
    },
    {
        "id": "cinnamon-cortado",
        "name": "Honey Cinnamon Cortado",
        "category": "coffee",
        "price": 4.25,
        "description": "Equal parts espresso and warm milk infused with raw local wildflower honey and Ceylon cinnamon.",
        "prepTimeMinutes": 3,
        "calories": 90,
        "tags": ["espresso", "balanced", "focus"],
        "moods": ["focus", "chill"],
        "image": "🍯"
    },
    {
        "id": "ceremonial-matcha",
        "name": "Uji Ceremonial Matcha Latte",
        "category": "tea",
        "price": 5.40,
        "description": "Stone-ground organic Kyoto matcha with creamy oat milk and a gentle whisper of vanilla bean.",
        "prepTimeMinutes": 3,
        "calories": 130,
        "tags": ["tea", "antioxidants", "vegan", "calm-focus"],
        "moods": ["focus", "chill", "wellness"],
        "image": "🍵"
    },
    {
        "id": "hibiscus-spritz",
        "name": "Hibiscus Rose Sparkling Spritz",
        "category": "refreshers",
        "price": 4.60,
        "description": "Tart Egyptian hibiscus flower infusion with sparkling mineral water, fresh mint, and rosewater.",
        "prepTimeMinutes": 2,
        "calories": 45,
        "tags": ["caffeine-free", "refreshing", "vegan"],
        "moods": ["refresh", "social", "afternoon"],
        "image": "🌺"
    },
    {
        "id": "yuzu-iced-tea",
        "name": "Yuzu Honey Jasmine Iced Tea",
        "category": "tea",
        "price": 4.85,
        "description": "Cold-infused delicate jasmine tea shaken with Japanese yuzu juice and blossom honey over crushed ice.",
        "prepTimeMinutes": 2,
        "calories": 70,
        "tags": ["refreshing", "light-caffeine"],
        "moods": ["refresh", "chill"],
        "image": "🍋"
    },
    {
        "id": "almond-croissant",
        "name": "Twice-Baked Almond Croissant",
        "category": "bakery",
        "price": 4.95,
        "description": "Flaky artisanal French butter croissant filled with almond frangipane cream and toasted almond slices.",
        "prepTimeMinutes": 1,
        "calories": 380,
        "tags": ["bakery", "sweet", "popular"],
        "moods": ["sweet", "chill", "morning-boost"],
        "image": "🥐"
    },
    {
        "id": "cardamom-bun",
        "name": "Swedish Cardamom Morning Bun",
        "category": "bakery",
        "price": 4.50,
        "description": "Twisted brioche dough laced with freshly crushed green cardamom, cinnamon butter, and pearl sugar.",
        "prepTimeMinutes": 1,
        "calories": 310,
        "tags": ["bakery", "spice", "vegetarian"],
        "moods": ["sweet", "chill"],
        "image": "🥨"
    },
    {
        "id": "avocado-tartine",
        "name": "Rustic Avocado Tartine",
        "category": "bites",
        "price": 8.50,
        "description": "Toasted country sourdough topped with smashed avocado, chili crunch, micro-greens, hemp seeds, and lime zest.",
        "prepTimeMinutes": 5,
        "calories": 340,
        "tags": ["savory", "vegan", "healthy", "high-protein"],
        "moods": ["focus", "wellness", "lunch"],
        "image": "🥑"
    },
    {
        "id": "banana-bread-vegan",
        "name": "Toasted Walnut & Chocolate Banana Bread",
        "category": "bakery",
        "price": 4.25,
        "description": "Dense, moist caramelized banana loaf with dark chocolate chunks and toasted California walnuts.",
        "prepTimeMinutes": 1,
        "calories": 290,
        "tags": ["vegan", "dairy-free", "sweet"],
        "moods": ["sweet", "chill"],
        "image": "🍌"
    }
]

# In-memory storage for orders, feedback, and community members
orders_db = [
    {
        "id": "ord-101",
        "customerName": "Elena Rostova",
        "tableNumber": "Table 2",
        "status": "brewing",
        "createdAt": "10:14 AM",
        "estimatedMinutes": 4,
        "totalPrice": 10.25,
        "items": [
            {
                "id": "item-1",
                "menuItemId": "flat-white",
                "name": "Velvet Flat White",
                "price": 4.75,
                "quantity": 1,
                "customization": {"milk": "oat", "size": "regular"}
            },
            {
                "id": "item-2",
                "menuItemId": "pistachio-latte",
                "name": "Pistachio Praline Latte",
                "price": 5.50,
                "quantity": 1,
                "customization": {"milk": "whole", "size": "regular"}
            }
        ]
    },
    {
        "id": "ord-102",
        "customerName": "David Chen",
        "tableNumber": "Table 4",
        "status": "pending",
        "createdAt": "10:18 AM",
        "estimatedMinutes": 6,
        "totalPrice": 10.15,
        "items": [
            {
                "id": "item-3",
                "menuItemId": "cold-brew-foam",
                "name": "Salted Caramel Foam Cold Brew",
                "price": 5.25,
                "quantity": 1
            },
            {
                "id": "item-4",
                "menuItemId": "almond-croissant",
                "name": "Twice-Baked Almond Croissant",
                "price": 4.95,
                "quantity": 1
            }
        ]
    }
]

community_db = [
    {
        "id": "mem-1",
        "name": "Marcus Vance",
        "avatar": "🎧",
        "tableNumber": "Table 1 (Window)",
        "workingOn": "Designing an indie iOS game & soundscapes",
        "interests": ["Game Design", "Ambient Music", "Espresso", "Pixel Art"],
        "openToChat": True
    },
    {
        "id": "mem-2",
        "name": "Priya Sharma",
        "avatar": "💻",
        "tableNumber": "Table 4 (Coworking)",
        "workingOn": "Building AI agents with Python & FastAPI",
        "interests": ["Python", "LLMs", "Startups", "Cold Brew"],
        "openToChat": True
    },
    {
        "id": "mem-3",
        "name": "Liam O'Connor",
        "avatar": "📖",
        "tableNumber": "Table 7 (Patio)",
        "workingOn": "Reading speculative fiction & screenwriting",
        "interests": ["Sci-Fi", "Creative Writing", "Ceremonial Matcha"],
        "openToChat": True
    }
]

feedback_db = [
    {
        "id": "fb-1",
        "rating": 5,
        "vibe": "focused",
        "temperatureComment": "just right",
        "musicVolume": "perfect",
        "comment": "Super productive environment, love the jazz playlist!",
        "createdAt": "10:05 AM"
    },
    {
        "id": "fb-2",
        "rating": 4,
        "vibe": "calm",
        "temperatureComment": "too cold",
        "musicVolume": "perfect",
        "comment": "A little chilly near the AC vent at table 3.",
        "createdAt": "10:12 AM"
    }
]

# ----------------- HELPER FUNCTIONS ----------------- #

def clean_json_markdown(text: str) -> str:
    """Strips markdown code fences (```json ... ```) from Gemini response."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

# ----------------- API ENDPOINTS ----------------- #

@app.get("/api/menu")
def get_menu():
    return CAFE_MENU

@app.get("/api/orders")
def get_orders():
    return orders_db

@app.post("/api/orders")
def create_order(order_data: OrderCreate):
    import time
    total = sum(i.price * i.quantity for i in order_data.items)
    new_order = {
        "id": f"ord-{int(time.time() % 1000)}",
        "customerName": order_data.customerName,
        "tableNumber": order_data.tableNumber,
        "status": "pending",
        "createdAt": "Just now",
        "estimatedMinutes": max(3, len([o for o in orders_db if o['status'] in ['pending', 'brewing']]) * 3),
        "totalPrice": round(total, 2),
        "priorityNotes": order_data.priorityNotes,
        "items": [item.dict() for item in order_data.items]
    }
    orders_db.insert(0, new_order)
    return new_order

@app.patch("/api/orders/{order_id}")
def update_order_status(order_id: str, update: OrderStatusUpdate):
    for order in orders_db:
        if order["id"] == order_id:
            order["status"] = update.status
            return order
    raise HTTPException(status_code=404, detail="Order not found")

@app.get("/api/community")
def get_community():
    return community_db

@app.post("/api/community")
def add_community_member(member: CommunityMemberCreate):
    import time
    new_mem = {
        "id": f"mem-{int(time.time() % 1000)}",
        "name": member.name,
        "avatar": "👋",
        "tableNumber": member.tableNumber,
        "workingOn": member.workingOn,
        "interests": member.interests,
        "openToChat": member.openToChat
    }
    community_db.insert(0, new_mem)
    return new_mem

@app.get("/api/feedback")
def get_feedback():
    return feedback_db

@app.post("/api/feedback")
def submit_feedback(fb: FeedbackCreate):
    import time
    new_fb = {
        "id": f"fb-{int(time.time() % 1000)}",
        "rating": fb.rating,
        "vibe": fb.vibe,
        "temperatureComment": fb.temperatureComment,
        "musicVolume": fb.musicVolume,
        "comment": fb.comment,
        "createdAt": "Just now"
    }
    feedback_db.insert(0, new_fb)
    return new_fb

# 1. SMARTER ORDERING (CONVERSATIONAL GEMINI AGENT)
@app.post("/api/chat")
async def chat_with_barista(request: ChatRequest):
    last_user_message = request.messages[-1].get("text", "") if request.messages else ""

    # Call Gemini if client is ready
    if gemini_client:
        try:
            menu_context = "\n".join([
                f"- ID: '{m['id']}', Name: '{m['name']}', Price: ${m['price']:.2f}, Category: {m['category']}, Tags: {m['tags']}, Description: '{m['description']}'"
                for m in CAFE_MENU
            ])

            prompt = f"""You are "Café Companion", a friendly, charismatic AI barista at an artisanal café.
Your goals:
1. Provide warm, concise, and helpful coffee and food suggestions.
2. Understand natural orders with modifications like milk type (whole, oat, almond, soy), sweetness, ice, and sizes.
3. If the user indicates they want to order something from the menu, specify it as structured JSON.

CURRENT MENU:
{menu_context}

CURRENT CART:
{json.dumps(request.currentCart)}

OUTPUT FORMAT (Respond with valid JSON only):
{{
  "reply": "Your conversational response as the barista to the customer (keep it warm, inviting, 1-2 sentences)",
  "cartActions": [
    {{
      "menuItemId": "id of the item from the menu",
      "quantity": 1,
      "customization": {{
        "milk": "oat" | "whole" | "almond" | "soy" | "none",
        "sweetness": "0%" | "25%" | "50%" | "75%" | "100%",
        "ice": "extra" | "regular" | "light" | "no-ice",
        "size": "regular" | "large",
        "extraNotes": "any specific customer request"
      }}
    }}
  ]
}}
If the customer is just asking questions without ordering, set "cartActions" to [].
Customer says: "{last_user_message}"
"""
            res = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            raw = clean_json_markdown(res.text)
            parsed = json.loads(raw)
            return {
                "reply": parsed.get("reply", "I'd love to prepare that for you! Would you like anything else?"),
                "cartActions": parsed.get("cartActions", []),
                "source": "gemini"
            }
        except Exception as err:
            print("Gemini chat fallback trigger:", err)

    # Local fallback heuristic
    lower = last_user_message.lower()
    matched = []
    for item in CAFE_MENU:
        parts = item["name"].lower().split()
        if any(len(p) > 3 and p in lower for p in parts) or item["id"] in lower:
            milk = None
            if "oat" in lower: milk = "oat"
            elif "almond" in lower: milk = "almond"
            elif "soy" in lower: milk = "soy"
            elif "whole" in lower: milk = "whole"

            matched.append({
                "menuItemId": item["id"],
                "quantity": 1,
                "customization": {
                    "milk": milk,
                    "size": "large" if "large" in lower else "regular",
                    "extraNotes": "Iced version" if "iced" in lower else None
                }
            })

    if matched:
        names = " and ".join([m["name"] for m in CAFE_MENU if m["id"] in [x["menuItemId"] for x in matched]])
        reply = f"You've got great taste! I've added the {names} to your order tray. Would you like anything else?"
    else:
        reply = "I'm right here! Let me know what you're craving or ask me for a recommendation."

    return {
        "reply": reply,
        "cartActions": matched,
        "source": "local-heuristic"
    }

# 2. DISCOVERY (TASTE & MOOD PAIRINGS)
@app.post("/api/recommend")
async def recommend_pairings(req: RecommendRequest):
    if gemini_client:
        try:
            prompt = f"""You are an expert café sommelier.
Based on the customer's state:
- Mood: "{req.mood}"
- Activity: "{req.activity}"
- Dietary/Preference: "{req.dietary}"

Here is the menu:
{json.dumps([{"id": m["id"], "name": m["name"], "category": m["category"], "price": m["price"], "tags": m["tags"], "moods": m["moods"]} for m in CAFE_MENU])}

Select the 2 best items from the menu (e.g. 1 drink + 1 pastry or pairing), and explain WHY they are the perfect match in 1 short poetic sentence.
Return valid JSON only:
{{
  "recommendations": [
    {{
      "itemId": "menu_id",
      "reason": "1 punchy sentence why this fits their vibe"
    }}
  ],
  "sommelierNote": "A warm 1-sentence note for the customer"
}}
"""
            res = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            raw = clean_json_markdown(res.text)
            return json.loads(raw)
        except Exception as e:
            print("Gemini recommendation error:", e)

    # Heuristic fallback
    mapping = {
        "focus": (["flat-white", "avocado-tartine"], "Crafted to fuel deep focus and sustained creative flow."),
        "chill": (["ceremonial-matcha", "cardamom-bun"], "Calming Kyoto green tea paired with aromatic cardamom."),
        "refresh": (["hibiscus-spritz", "banana-bread-vegan"], "Crisp effervescence balanced with caramelized walnut banana bread."),
        "sweet": (["pistachio-latte", "almond-croissant"], "Indulgent roasted pistachio cream paired with buttery almond frangipane.")
    }
    items, note = mapping.get(req.mood, (["flat-white", "almond-croissant"], "A classic pairing to elevate your café visit."))
    return {
        "recommendations": [
            {"itemId": item_id, "reason": "Hand-crafted to match your state of mind today."}
            for item_id in items
        ],
        "sommelierNote": note
    }

# 3. UNDERSTAND THE ROOM (LIVE SENTIMENT & BARISTA INTELLIGENCE)
@app.post("/api/sentiment")
async def analyze_room_sentiment(req: SentimentRequest):
    feedbacks = req.feedbacks or feedback_db
    queue_len = req.queueLength or len([o for o in orders_db if o["status"] in ["pending", "brewing"]])

    if gemini_client and feedbacks:
        try:
            prompt = f"""You are an AI Café Operations & Atmosphere Intelligence Agent.
Analyze the following real-time customer sentiment feedbacks and current queue depth:

Current Queue Depth: {queue_len} active orders
Customer Feedbacks:
{json.dumps(feedbacks)}

Generate a live Room Pulse analysis for the Barista & Café team in JSON format:
{{
  "overallScore": number (1.0 to 5.0),
  "vibeTag": "string (e.g. Focused & Cozy / Lively Tempo / Chilly Acoustics)",
  "liveNotice": "1-sentence executive summary for the barista on shift",
  "actionableBaristaTips": [
    "Concrete tip 1",
    "Concrete tip 2"
  ],
  "estimatedWaitMinutes": number
}}
"""
            res = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            raw = clean_json_markdown(res.text)
            return json.loads(raw)
        except Exception as e:
            print("Gemini sentiment error:", e)

    # Fallback calculation
    avg_score = sum(f.get("rating", 4) for f in feedbacks) / max(1, len(feedbacks))
    return {
        "overallScore": round(avg_score, 1),
        "vibeTag": "High Buzz & Momentum" if queue_len > 4 else "Calm, Focused & Welcoming",
        "liveNotice": "Atmosphere is serene with high customer satisfaction across tables.",
        "actionableBaristaTips": [
            "Keep oat milk cartons prepped for the upcoming wave.",
            "Acoustic balance is good; warm jazz playlist is hitting the spot."
        ],
        "estimatedWaitMinutes": max(3, queue_len * 3)
    }

# 4. CONNECT PEOPLE (COWORKING LOUNGE & ICEBREAKER GENERATOR)
@app.post("/api/connect")
async def generate_icebreaker(req: ConnectRequest):
    if gemini_client:
        try:
            prompt = f"""You are a warm, socially perceptive community connector in a modern café coworking space.
User A:
- Name: "{req.userProfile.get('name')}"
- Working on: "{req.userProfile.get('workingOn')}"
- Interests: {json.dumps(req.userProfile.get('interests', []))}

User B (at Table {req.otherMember.get('tableNumber')}):
- Name: "{req.otherMember.get('name')}"
- Working on: "{req.otherMember.get('workingOn')}"
- Interests: {json.dumps(req.otherMember.get('interests', []))}

Generate a friendly, natural, and low-pressure icebreaker and common topic that User A could say to User B over coffee.
Return valid JSON only:
{{
  "commonGround": "1 sentence highlighting what they both share",
  "suggestedIcebreaker": "A casual, polite opening question",
  "discussionTopic": "A fun question or topic to explore"
}}
"""
            res = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            raw = clean_json_markdown(res.text)
            return json.loads(raw)
        except Exception as e:
            print("Gemini connect error:", e)

    interest = req.otherMember.get("interests", ["creativity"])[0] if req.otherMember.get("interests") else "great ideas"
    return {
        "commonGround": f"Both curious creators passionate about {interest} and building cool things.",
        "suggestedIcebreaker": f"“Hey {req.otherMember.get('name')}! I noticed you're working on {req.otherMember.get('workingOn')} — how is that going?”",
        "discussionTopic": "Sharing favorite creative workflows and tools over a cup of coffee."
    }

# ----------------- STATIC FRONTEND SERVING ----------------- #

# Ensure static directory exists
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_index():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8080))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=True)
