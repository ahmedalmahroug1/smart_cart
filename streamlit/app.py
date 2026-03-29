import os
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from gtts import gTTS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/ask_guide', methods=['POST'])
def ask_guide():
    data = request.get_json()
    user_query = data.get('query')

    try:
        
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": os.getenv("SYSTEM_PROMPT")},
                {"role": "user", "content": user_query}
            ]
        )
        answer = completion.choices[0].message.content

        # 2. تحويل النص لصوت باستخدام gTTS
        unique_id = os.urandom(4).hex()
        audio_filename = f"guide_voice_{unique_id}.mp3"
        audio_path = os.path.join("static", audio_filename)
        
        tts = gTTS(text=answer, lang='ar')
        tts.save(audio_path)

        return jsonify({
            "response": answer,
            "audio_url": f"/static/{audio_filename}"
        })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"response": "عذراً، حدث خطأ في النظام."}), 500

if __name__ == '__main__':
    app.run(debug=True)