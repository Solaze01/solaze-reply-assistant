import os
from groq import Groq
from flask import Flask, request, render_template

app = Flask(__name__)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@app.route("/", methods=["GET", "POST"])
def home():
    reply = ""
    message = ""
    tone = "professional"

    if request.method == "POST":
        message = request.form["message"]
        tone = request.form["tone"]

        cleaned_message = message.strip().lower()

        invalid_patterns = [
            "how do i",
            "how can i",
            "does this",
            "should i",
            "what should i",
            "can you help me",
            "help me write",
            "help me say",
            "how to tell",
            "how do you tell",
        ]

        system_prompt = f"""
You are a message rewriting assistant.

Your job is to rewrite the user's message in a {tone} tone.

STRICT RULES:
- Do NOT respond to the message.
- Do NOT reply to the message.
- Do NOT add words like "too", "also", or anything that implies a response.
- Do NOT assume a conversation.
- Keep the exact meaning the same.
- Rewrite ONLY what is given.
- If the message is a question, keep it as a question.
- If the message is a request, keep it as a request.
- If the message is a statement, keep it as a statement.
- If the message is already correct, return it with minor improvement only.
- Return only the rewritten message.

Examples:
User: I love you
Output: I love you.

User: Can you buy me a car?
Output: Could you buy me a car?

User: Did you hear from Emily yet?
Output: Have you heard from Emily yet?

User: i go church later call u
Output: I'm going to church later. Call me.
"""

        if message.strip() == "":
            reply = "Please enter a message first."

        elif any(pattern in cleaned_message for pattern in invalid_patterns):
            reply = "Please paste the exact message you want rewritten, not a question or advice request."

        else:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ]
            )

            reply = response.choices[0].message.content

    return render_template("index.html", reply=reply, message=message, tone=tone)

if __name__ == "__main__":
    app.run(debug=True)