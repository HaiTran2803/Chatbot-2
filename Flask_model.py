import os
import json
from flask import Flask, request, jsonify, render_template, session
import openai
from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
if not OPENAI_API_KEY:
    raise EnvironmentError('Please set OPENAI_API_KEY in your environment or .env file')

openai.api_key = OPENAI_API_KEY
# Optionally set model via env var
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o')

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'change-me')

@app.route('/')
def index():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json() or {}
    user_msg = data.get('message', '').strip()
    if not user_msg:
        return jsonify({'error': 'No message provided'}), 400

    # Keep a simple conversation history in session (small demo only)
    history = session.get('history', [])
    history.append({'role': 'user', 'content': user_msg})

    try:
        # Call OpenAI Chat Completions API
        # Use messages format: include a system prompt for behavior if desired
        messages = [
        { 'role': 'system', 'content': 'You are a helpful assistant.' }
        ] + history

        response = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=messages,
            max_tokens=512,
            temperature=0.7
        )

        assistant_text = response['choices'][0]['message']['content']

        # Append assistant reply to session history
        history.append({'role': 'assistant', 'content': assistant_text})
        # Keep history length small
        session['history'] = history[-10:]

        return jsonify({'reply': assistant_text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
