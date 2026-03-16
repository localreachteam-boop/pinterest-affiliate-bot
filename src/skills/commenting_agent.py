import json
import os
import time
from src.ai_generator import AIGenerator

class CommentingAgent:
    """
    Skill: AI Commenter 🤖💬
    Purpose: Engage with the community, provide helpful advice, and subtle link placement.
    Strategy: Auth-First (Helpfulness > Spam)
    """
    def __init__(self, ai_generator=None):
        self.ai = ai_generator or AIGenerator()
        self.brand_voice = "Helpful, enthusiastic, and expert-level advice about home and kitchen gadgets. Brand: Alula Store."

    def generate_response(self, comment_text, product_context):
        """
        Generates a human-like, helpful response to a comment.
        """
        prompt = f"""
        You are the AI community manager for Alula Store.
        Brand Voice: {self.brand_voice}
        
        Comment from user: "{comment_text}"
        Product identified: "{product_context}"
        
        Rules:
        1. Be genuinely helpful.
        2. Do not sound like a bot.
        3. If they ask a question, answer it accurately.
        4. Subtlely mention that they can find more info at the link in our bio.
        5. Keep it under 200 characters.
        
        Response:
        """
        response = self.ai.generate_text(prompt)
        return response.strip()

    def process_pending_comments(self, bot, board_url):
        """
        Uses the provided bot to find and reply to comments.
        """
        print(f"💬 CommentingAgent: Checking for new activity on {board_url}...")
        
        # This will call bot.get_comments_to_reply_to()
        # For now, we simulate the flow until we implement the bot methods
        comments = bot.get_comments_to_reply_to(board_url)
        
        replied_count = 0
        for comment in comments:
            reply_text = self.generate_response(comment['text'], comment['product'])
            print(f"🤖 AI Response Draft: {reply_text}")
            
            success = bot.post_comment_reply(comment['pin_url'], comment['id'], reply_text)
            if success:
                replied_count += 1
                print(f"✅ Replied to comment ID: {comment['id']}")
            
            time.sleep(2) # Humanizer delay
            
        return replied_count

if __name__ == "__main__":
    agent = CommentingAgent()
    test_comment = "Does this slushy maker work with just juice or do I need to add sugar?"
    print(agent.generate_response(test_comment, "Ninja Slushi XXL"))
