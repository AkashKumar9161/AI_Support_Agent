from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Conversation, Message
from .services.openai_service import generate_ai_response
from knowledge.models import KnowledgeBase


class ChatAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):

        user_message = request.data.get("message")

        if not user_message:
            return Response({"error": "Message is required"}, status=400)

        # Clean message
        user_message_clean = user_message.lower().strip()

        # Get or create conversation
        conversation, created = Conversation.objects.get_or_create(
            user=request.user
        )

        # Save user message
        Message.objects.create(
            conversation=conversation,
            role="user",
            content=user_message
        )

        # -----------------------------
        # 🔎 Fetch Relevant Knowledge
        # -----------------------------
        knowledge_entries = KnowledgeBase.objects.all()
        relevant_info = ""

        for entry in knowledge_entries:
            keywords = [k.strip().lower() for k in entry.keywords.split(",")]

            for keyword in keywords:
                if keyword and keyword in user_message_clean:
                    relevant_info += f"\nQ: {entry.question}\nA: {entry.answer}\n"
                    break  # Stop checking more keywords once matched

        # -----------------------------
        # 📜 Fetch Conversation History
        # -----------------------------
        messages = []

        # System Prompt
        system_prompt = f"""
You are a professional AI support agent.

Use the following knowledge base to answer the user:

{relevant_info}

If the answer is not found in the knowledge base, say:
'Please contact the support team.'
"""

        messages.append({
            "role": "system",
            "content": system_prompt
        })

        # Get last 10 messages for memory
        last_messages = conversation.messages.all().order_by("-timestamp")[:10]

        for msg in reversed(last_messages):
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

        # -----------------------------
        # 🤖 Generate AI Response
        # -----------------------------
        ai_reply = generate_ai_response(messages)

        # Save AI reply
        Message.objects.create(
            conversation=conversation,
            role="assistant",
            content=ai_reply
        )

        return Response({
            "reply": ai_reply
        })
