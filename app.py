from flask import Flask, render_template, request
import math
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask import Flask, render_template, request, redirect, url_for, send_file
from pytube import YouTube
from transformers import pipeline
import threading
import os
import random
import re
import qrcode
import io
import base64
from flask import send_file
import subprocess

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("home.html")
'''
    <h1>My Python Projects Portfolio</h1>
    <ul>
        <li><a href="/calculator">Calculator</a></li>
        <!-- Add more: <a href="/todo">Todo List</a>, etc. later -->
    </ul>
    '''


# Store data in memory (you can use a database later)
# these are lists that will hold our todos and flashcards while the app is running
todos = []
flashcard_sets = []
# store quiz questions in memory (like flashcards)
quiz_questions = [
    {"question": "What is 2+2?", "answer": "4"},
    {"question": "Capital of France?", "answer": "Paris"},
]
# Load model once when app starts (takes a few seconds)
print("Loading AI model... (this happens once)")
ai_chatbot = pipeline("text-generation", model="distilgpt2")
print("Model loaded!")
# Store chat history
ai_chat_history = []


#version two for chatgpt
smart_chat_history = []
user_memory = {}
# Smart chatbot responses with patterns
chatbot_brain = {
    'hello|hi|hey|sup|yo': [
        "Hey! What's up?",
        "Hi there! How can I help you today?",
        "Hello! Ready to chat?",
    ],
    'how are you|hows it going|whats up': [
        "I'm doing great! Thanks for asking. How about you?",
        "I'm good! Just here to chat with you. What's on your mind?",
        "Doing well! What brings you here today?",
    ],
    'my name is (.+)': [
        "Nice to meet you, {name}! I'll remember that.",
        "Hey {name}! Great to meet you!",
    ],
    'what is my name|who am i|do you remember me': [
        "You're {name}! Of course I remember.",
        "Your name is {name}!",
    ],
    'your name|who are you': [
        "I'm a chatbot you built from scratch! Pretty cool, right?",
        "I'm your custom AI assistant—built with Python and pattern matching!",
    ],
    'help|what can you do': [
        "I can chat with you, remember your name, tell jokes, and keep you company while studying!",
        "Try asking me about my favorite color, tell me a joke, or just chat casually!",
    ],
    'joke|funny|make me laugh': [
        "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
        "What's a programmer's favorite hangout spot? The Foo Bar!",
        "Why did the developer go broke? Because they used up all their cache!",
        "How many programmers does it take to change a light bulb? None, that's a hardware problem!",
    ],
    'favorite color|what color': [
        "I love purple—it matches your website aesthetic! 💜",
        "Definitely lavender. Very calming and beautiful.",
    ],
    'thank|thanks': [
        "You're welcome! Happy to help!",
        "No problem! That's what I'm here for!",
        "Anytime! 😊",
    ],
    'bye|goodbye|see you|later': [
        "Goodbye! Come back anytime!",
        "See you later! Keep building cool stuff!",
        "Bye! Don't forget to take breaks!",
    ],
    'good|great|awesome|nice': [
        "That's awesome! Glad to hear it!",
        "Nice! What else is going on?",
        "Great to hear! 😊",
    ],
    'bad|sad|not good|terrible': [
        "Sorry to hear that. Want to talk about it?",
        "That's tough. I'm here if you need to chat.",
        "Things will get better! Hang in there.",
    ],
    'study|homework|school|college': [
        "Studying is tough! Make sure to take breaks every 25 minutes (Pomodoro style).",
        "Remember: break big tasks into small chunks. You got this!",
        "Pro tip: teach what you learn to someone else. It helps you remember better!",
    ],
    'love you|i love you': [
        "Aww, that's sweet! I'm just code, but I appreciate you too! ❤️",
        "You're awesome! Keep being you!",
    ],
}

def get_smart_response(user_message):
    """Smart pattern matching with memory"""
    user_message_lower = user_message.lower()
    
    # Check for name in message and remember it
    name_match = re.search(r'my name is (\w+)', user_message_lower)
    if name_match:
        user_memory['name'] = name_match.group(1).capitalize()
        return f"Nice to meet you, {user_memory['name']}! I'll remember that."
    
    # Check each pattern
    for pattern, responses in chatbot_brain.items():
        match = re.search(pattern, user_message_lower)
        if match:
            response = random.choice(responses)
            
            # Handle name recall
            if '{name}' in response:
                if 'name' in user_memory:
                    response = response.format(name=user_memory['name'])
                else:
                    return "I don't know your name yet! What should I call you?"
            
            return response
    
    # Default responses if no pattern matches
    default_responses = [
        "That's interesting! Tell me more.",
        "I'm still learning! Can you rephrase that?",
        "Hmm, interesting point. What else would you like to talk about?",
        "I'm not sure I understand, but I'm here to chat!",
        "Can you tell me more about that?",
    ]
    return random.choice(default_responses)

@app.route('/smartchat', methods=['GET', 'POST'])
def smart_chat():
    global smart_chat_history
    
    if request.method == 'POST':
        # Clear chat
        if request.form.get('clear'):
            smart_chat_history = []
            user_memory.clear()
            return redirect(url_for('smart_chat'))
        
        user_message = request.form.get('message')
        
        if user_message:
            # Add user message
            smart_chat_history.append({"role": "user", "content": user_message})
            
            # Get bot response
            bot_response = get_smart_response(user_message)
            
            # Add bot response
            smart_chat_history.append({"role": "assistant", "content": bot_response})
        
        return redirect(url_for('smart_chat'))
    
    return render_template('smartchat.html', chat_history=smart_chat_history)

@app.route("/calculator", methods=["GET", "POST"])
def calculator():
    result = ""
    if request.method == "POST":
        try:
            num1 = float(request.form["num1"]) if request.form["num1"] else 0
            num2 = float(request.form["num2"]) if request.form["num2"] else 0
            op = request.form["operation"]

            if op == "add":
                result = f"{num1} + {num2} = {num1 + num2}"
            elif op == "subtract":
                result = f"{num1} - {num2} = {num1 - num2}"
            elif op == "multiply":
                result = f"{num1} * {num2} = {num1 * num2}"
            elif op == "divide":
                if num2 != 0:
                    result = f"{num1} / {num2} = {num1 / num2}"
                else:
                    result = "Error: Division by zero!"
            elif op == "sqrt":
                if num1 >= 0:
                    result = f"√{num1} = {math.sqrt(num1)}"
                else:
                    result = "Error: Cannot take square root of a negative number!"
            elif op == "power":
                result = f"{num1} ^ {num2} = {math.pow(num1, num2)}"
            else:
                result = "Unknown operation"
        except ValueError:
            result = "Error: Enter valid numbers!"
    return render_template("calculator.html", result=result)

# Todo List
# this route handles both showing the list (GET) and adding new tasks (POST)
@app.route('/todo', methods=['GET', 'POST'])
def todo():
    # check if someone submitted the form (POST request)
    if request.method == 'POST':
        # grab the task from the form input
        task = request.form.get('task')
        # add it to our todos list as a dictionary with task text and completed status
        todos.append({'task': task, 'completed': False})
        # redirect back to the todo page so it refreshes with the new task
        return redirect(url_for('todo'))
    # if it's just a GET request, show the todo page with all current todos
    return render_template('todo.html', todos=todos)

#color picker
@app.route('/colorpicker')
def color_picker():
    return render_template('colorpicker.html')

# Random Quote Generator
# simple GET route that picks a random quote and displays it
@app.route('/quotegenerator', methods=['GET', 'POST'])
def quote_generator():
    # hardcoded list of quotes (could pull from an API later)
    quotes = [
        {"text": "Mine has been a life of much shame. I can't even guess myself what it must be to live the life of a human being.", "author": "Osamu Dazai"},
        {"text": "Innovation distinguishes between a leader and a follower.", "author": "Steve Jobs"},
        {"text": "What is freedom, when demanded of you by a god", "author": "Venti"},
        {"text": "Life is what happens when you're busy making other plans.", "author": "John Lennon"},
         {"text": "The purpose of our lives is to be happy.", "author": "Dalai Lama"},
         {"text": "Get busy living or get busy dying.", "author": "Stephen King"},
         {"text":"Your worst sin is that you have destroyed and betrayed yourself for nothing" , "author":"Fyodor Dostoevsky"},
    ]
    # pick one random quote from the list
    quote = random.choice(quotes)
    # send it to the template to display
    return render_template('quotegenerator.html', quote=quote)

# Quiz Maker
# handles both showing the quiz and submitting answers
@app.route('/quizmaker', methods=['GET', 'POST'])
def quiz_maker():
    if request.method == 'POST':
        # read new question + answer from the form
        new_q = request.form.get('new_question')
        new_a = request.form.get('new_answer')

        # if both exist, add to the in‑memory list
        if new_q and new_a:
            quiz_questions.append({"question": new_q, "answer": new_a})

        # then redirect so refresh doesn’t resubmit the form
        return redirect(url_for('quiz_maker'))

    # on GET just show all questions
    return render_template('quizmaker.html', questions= quiz_questions)

# lets you add flashcards and view them
@app.route('/flashcards', methods=['GET', 'POST'])
def flashcards():
    # if adding a new flashcard
    if request.method == 'POST':
        # get the term and definition from the form
        term = request.form.get('term')
        definition = request.form.get('definition')
        # add them to our flashcard list
        flashcard_sets.append({'term': term, 'definition': definition})
        # refresh the page to show the new flashcard
        return redirect(url_for('flashcards'))
    # show all flashcards
    return render_template('flashcards.html', flashcards=flashcard_sets)

# Timer
# just loads the timer page (the actual timer logic will be in JavaScript)
@app.route('/timer')
def timer():
    return render_template('timer.html')

# QR Code Generator
# creates a QR code from whatever text you input
@app.route('/qr', methods=['GET', 'POST'])
def qr_generator():
    # start with no image
    qr_image = None
    # if someone submitted text to convert
    if request.method == 'POST':
        # grab the data they want to encode
        data = request.form.get('data')
        # create a QR code object with settings
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        # add the user's data to it
        qr.add_data(data)
        # generate the QR code
        qr.make(fit=True)
        # make it into a black and white image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64 for display
        # save the image to a buffer (temporary memory storage)
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        # convert to base64 so we can embed it directly in HTML
        qr_image = base64.b64encode(buffer.getvalue()).decode()
    # show the page (with QR code if one was generated)
    return render_template('qr.html', qr_image=qr_image)

# Music Player
# displays a music player with a playlist
@app.route('/musicplayer')
def music_player():
    # List all .mp3 files in /static/downloads/ folder
    download_folder = os.path.join(app.static_folder, 'downloads')
    songs = []
    if os.path.exists(download_folder):
        for fname in os.listdir(download_folder):
            if fname.lower().endswith('.mp3'):
                songs.append({"title": fname, "file": f"downloads/{fname}"})
    return render_template('musicplayer.html', playlist=songs)

#videoplayerss
@app.route('/videoplayer')
def video_player():
    # List all .mp4 files in /static/downloads/ folder
    download_folder = os.path.join(app.static_folder, 'downloads')
    videos = []
    if os.path.exists(download_folder):
        for fname in os.listdir(download_folder):
            if fname.lower().endswith('.mp4'):
                videos.append({"title": fname, "file": f"downloads/{fname}"})
    return render_template('videoplayer.html', playlist=videos)


# Route handles both GET (show page) and POST (download video)
@app.route('/ytdownloader', methods=['GET', 'POST'])
def yt_downloader():
    # Variables to pass to template
    message = ""  # Feedback message to user (success/error)
    filename = None  # (not used yet, but could show downloaded file name)

    # Check if user submitted the form (POST request)
    if request.method == 'POST':
        # Get the YouTube URL from the form input
        video_url = request.form.get('video_url')
        
        # Get user's choice: 'mp3' or 'mp4' from radio buttons
        format_choice = request.form.get('format')  # 'mp3' or 'mp4'

        try:
            # Create downloads folder if it doesn't exist
            # os.path.join() builds the path: 'static/downloads'
            download_folder = os.path.join('static', 'downloads')
            # os.makedirs() creates the folder; exist_ok=True means "don't error if it already exists"
            os.makedirs(download_folder, exist_ok=True)

            # Build different yt-dlp commands based on user's choice
            if format_choice == 'mp3':
                # Download audio only and convert to MP3
                cmd = [
                    'yt-dlp',  # the program we're calling
                    '-x',  # extract audio (no video)
                    '--audio-format', 'mp3',  # convert audio to MP3
                    '-o', os.path.join(download_folder, '%(title)s.%(ext)s'),  # output path; %(title)s = video title, %(ext)s = file extension
                    video_url  # the YouTube link to download
                ]
            else:  # user chose mp4
                # Download best video+audio combo as MP4
                cmd = [
                    'yt-dlp',  # the program we're calling
                    '-f', 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',  # format: best video+audio in mp4
                    '--merge-output-format', 'mp4',  # merge video and audio into .mp4
                    '-o', os.path.join(download_folder, '%(title)s.%(ext)s'),  # output path
                    video_url  # the YouTube link to download
                ]

            # Run the yt-dlp command in terminal
            # subprocess.run() executes the command; captures output and errors
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Check if command succeeded (returncode 0 = success)
            if result.returncode == 0:
                message = f"Download successful as {format_choice.upper()}!"
            else:
                # If failed, show the error message from yt-dlp
                message = "Download failed: " + result.stderr
        
        except Exception as e:
            # Catch any Python errors (like file permissions, missing yt-dlp, etc.)
            message = f"Error: {e}"

    # Render the template (on GET: show empty form; on POST: show form + message)
    return render_template('ytdownloader.html', message=message)



@app.route('/studyspace', methods=['GET', 'POST'])
def study_space():
    # Get all downloaded MP3s from static/downloads
    download_folder = os.path.join(app.static_folder, 'downloads')
    music_files = []
    if os.path.exists(download_folder):
        for fname in os.listdir(download_folder):
            if fname.lower().endswith('.mp3'):
                music_files.append({"title": fname, "file": f"downloads/{fname}"})
    
    return render_template('studyspace.html', music_files=music_files)

@app.route('/aichat', methods=['GET', 'POST'])
def ai_chat():

    global ai_chat_history
    
    if request.method == 'POST':
        # Clear chat
        if request.form.get('clear'):
            ai_chat_history = []
            return redirect(url_for('ai_chat'))
        
        user_message = request.form.get('message')
        
        if user_message:
            # Add user message
            ai_chat_history.append({"role": "user", "content": user_message})
            
            try:
                # Generate AI response
                result = ai_chatbot(user_message, max_length=100, num_return_sequences=1)
                ai_response = result[0]['generated_text']
                
                # Add AI response
                ai_chat_history.append({"role": "assistant", "content": ai_response})
            except Exception as e:
                ai_chat_history.append({"role": "assistant", "content": f"Error: {e}"})
        
        return redirect(url_for('ai_chat'))
    
    return render_template('aichat.html', chat_history=ai_chat_history)
if __name__ == "__main__":
    app.run(debug=True)
