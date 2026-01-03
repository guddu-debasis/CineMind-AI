from flask import Flask, render_template, request, jsonify
from prompt import process_movie_query
import os

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/query', methods=['POST'])
def query_agent():
    data = request.json
    query_text = data.get('query')
    
    if not query_text:
        return jsonify({'error': 'No query provided'}), 400
    
    try:
        response = process_movie_query(query_text)
        return jsonify({'result': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
