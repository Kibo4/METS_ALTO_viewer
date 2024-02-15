import base64
import io
import mimetypes
import os

from flask import Flask, render_template, request, jsonify, send_file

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

@app.route('/get_image', methods=['POST'])
def get_image():
    user_path = request.form.get('path')
    file_name = request.form.get('fileName')
    image_path = os.path.join(user_path, file_name)
    mimetype, _ = mimetypes.guess_type(image_path)
    with open(image_path, 'rb') as image_file:
        image_data = image_file.read()
    image_base64 = base64.b64encode(image_data).decode('utf-8')

    return {'image': image_base64, 'mimetype': mimetype}


    # return send_file(image_path, mimetype=mimetype)


if __name__ == '__main__':
    app.run(debug=True)
