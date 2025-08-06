from flask import Flask, request, jsonify, send_from_directory
import aiml
import requests
import os
from dotenv import load_dotenv

app = Flask(__name__, static_folder='.', static_url_path='')

kernel = aiml.Kernel()
kernel.learn("books.aiml")

load_dotenv()
API_KEY = os.getenv('GOOGLE_BOOKS_API_KEY')


def get_book_info(query):
    url = f"https://www.googleapis.com/books/v1/volumes?q={query}&key={API_KEY}"
    response = requests.get(url)
    data = response.json()
    if "items" in data:
        book = data["items"][0]["volumeInfo"]
        title = book.get("title", "Unknown Title")
        authors = ", ".join(book.get("authors", ["Unknown Author"]))
        description = book.get("description", "No description available.")
        return f"Title: {title}\nAuthor: {authors}\nDescription: {description[:150]}..."
    else:
        return "Sorry, I couldn't find any book with that name."

@app.route('/')
def index():
    return send_from_directory('.', 'chatbot.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_input = data.get('message', '')
    # Use Google Books API if message contains 'book' or is likely a book title/author
    if user_input.strip() and ("book" in user_input.lower() or len(user_input.split()) <= 5):
        response = get_book_info(user_input)
        # If Google Books API returns not found, fallback to AIML
        if response.startswith("Sorry, I couldn't find"):
            response = kernel.respond(user_input.upper())
            if not response.strip():
                response = "Sorry, I didn't understand that. Please ask me something about books."
    else:
        response = kernel.respond(user_input.upper())
        if not response.strip():
            response = "Sorry, I didn't understand that. Please ask me something about books."
    return jsonify({'response': response})

@app.route('/tokens', methods=['POST'])
def tokens():
    data = request.get_json()
    user_input = data.get('message', '')
    tokens = user_input.strip().split()
    return jsonify({'tokens': tokens})

@app.route('/token_info', methods=['POST'])
def token_info():
    data = request.get_json()
    user_input = data.get('message', '')
    tokens = user_input.strip().split()
    token_infos = []
    for token in tokens:
        response = kernel.respond(token.upper())
        if not response.strip():
            response = f"No specific info found for '{token}'."
        token_infos.append({'token': token, 'info': response})
    return jsonify({'token_infos': token_infos})

if __name__ == '__main__':
    app.run(debug=True)
