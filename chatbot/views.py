from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import ChatSession, ChatMessage
import json
import uuid


CAKEBOT_RESPONSES = {
    'greeting': [
        "Hi there! 🎂 I'm CakeBot from SweetLayers! How can I help you design your dream cake today?",
        "Welcome to SweetLayers! 🎂 I'm here to help you create the perfect cake. What occasion are you celebrating?",
    ],
    'birthday': [
        "Birthday cakes are our specialty! 🎂 We have chocolate, vanilla, butterscotch, and red velvet flavors. Would you like to customize one?",
    ],
    'wedding': [
        "Wedding cakes are so special! 💍 We offer elegant designs with multiple tiers. What flavor are you thinking of?",
    ],
    'price': [
        "Our cakes start from ₹500 for a basic 500g cake. Customization options like premium flavors, special shapes, and extra toppings are additional. Would you like a detailed price breakdown?",
    ],
    'delivery': [
        "We deliver across the city! 🚚 Delivery is free for orders above ₹1000. You can choose morning (9-12), afternoon (1-5), or evening (6-9) slots.",
    ],
    'track': [
        "To track your order, please provide your order number (format: SWT-2024-XXXXXX). I'll give you real-time status!",
    ],
    'flavors': [
        "We have Chocolate (+₹150), Vanilla (free), Butterscotch (+₹150), Red Velvet (+₹200), Pineapple (+₹100), and Strawberry (+₹100). Which sounds delicious to you?",
    ],
    'default': [
        "That's interesting! 🎂 Tell me more about what kind of cake you're looking for - occasion, flavor preference, or budget? I'm here to help!",
    ],
}


def get_bot_response(user_message):
    """Generate bot response based on user message"""
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['hi', 'hello', 'hey', 'help']):
        return CAKEBOT_RESPONSES['greeting'][0]
    elif 'birthday' in message_lower:
        return CAKEBOT_RESPONSES['birthday'][0]
    elif 'wedding' in message_lower:
        return CAKEBOT_RESPONSES['wedding'][0]
    elif any(word in message_lower for word in ['price', 'cost', 'rate', 'how much']):
        return CAKEBOT_RESPONSES['price'][0]
    elif any(word in message_lower for word in ['delivery', 'deliver', 'shipping']):
        return CAKEBOT_RESPONSES['delivery'][0]
    elif any(word in message_lower for word in ['track', 'status', 'order number']):
        return CAKEBOT_RESPONSES['track'][0]
    elif any(word in message_lower for word in ['flavor', 'flavour', 'taste']):
        return CAKEBOT_RESPONSES['flavors'][0]
    elif 'thank' in message_lower:
        return "You're welcome! 🎂 Happy to help! Would you like to start designing your cake now?"
    else:
        return CAKEBOT_RESPONSES['default'][0]


@csrf_exempt
def chatbot_message(request):
    """Handle chatbot messages"""
    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get('message', '')
        session_id = data.get('session_id', str(uuid.uuid4()))
        
        # Get or create session
        if request.user.is_authenticated:
            session, _ = ChatSession.objects.get_or_create(
                session_id=session_id,
                defaults={'user': request.user}
            )
        else:
            session, _ = ChatSession.objects.get_or_create(
                session_id=session_id
            )
        
        # Save user message
        ChatMessage.objects.create(
            session=session,
            sender='USER',
            message=user_message
        )
        
        # Get bot response
        bot_response = get_bot_response(user_message)
        
        # Save bot response
        ChatMessage.objects.create(
            session=session,
            sender='BOT',
            message=bot_response
        )
        
        return JsonResponse({
            'success': True,
            'message': bot_response,
            'session_id': session.session_id
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})


def chatbot_page(request):
    """Render chatbot page"""
    return render(request, 'chatbot/chatbot.html')