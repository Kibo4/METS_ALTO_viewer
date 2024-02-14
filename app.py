import os

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')
def get_files(path):
    files = []
    try:
        for entry in os.listdir(path):
            full_path = os.path.join(path, entry)
            files.append({
                'name': entry,
                'type': 'Folder' if os.path.isdir(full_path) else 'File',
                'children': get_files(full_path) if os.path.isdir(full_path) else None
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    return files

@app.route('/get_files', methods=['POST'])
def get_files_route():
    path = request.form['path']
    result = get_files(path)
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)
