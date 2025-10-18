import os
import gradio as gr
import requests

# Your FastAPI backend chat endpoint
BACKEND_URL = os.getenv("BACKEND_URL", "http://zaman_backend:8000/chat/ask")

def chat_with_backend(message, history):
    if not message:
        return history, history

    payload = {
        "user_id": 1,  # default test user (replace with real user later)
        "message": message
    }

    try:
        resp = requests.post(BACKEND_URL, json=payload, timeout=30)
        if resp.ok:
            data = resp.json()
            reply = data.get("reply", "⚠️ No response")
        else:
            reply = f"❌ Error: {resp.status_code}"
    except Exception as e:
        reply = f"⚠️ {e}"

    history.append((message, reply))
    return history, history



def create_ui():
    with gr.Blocks(title="💬 ZamanBank AI Assistant") as demo:
        gr.Markdown(
            """
            ## 🏦 ZamanBank AI Assistant
            Chat with your smart financial assistant.<br>
            Type your question below 👇
            """
        )

        chatbot = gr.Chatbot(label="Zaman AI Chat")
        msg = gr.Textbox(label="Your message", placeholder="Type something like 'Check my balance'")
        state = gr.State([])

        msg.submit(chat_with_backend, [msg, state], [chatbot, state])
        gr.ClearButton(components=[msg, chatbot, state])

    return demo


if __name__ == "__main__":
    ui = create_ui()
    ui.launch(server_name="0.0.0.0", server_port=7860, debug=True)