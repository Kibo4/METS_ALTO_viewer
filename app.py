import base64
import mimetypes
import os
from typing import List, Dict, Tuple

from flask import Flask, render_template, request, jsonify, send_file

from Classes.AltoElements.GraphicalElement import GraphicalElement
from Classes.AltoElements.TextBlocsLinesStrings import TextBlock
from Classes.MetsElements.METS import METS
from utils import convert_tiff_to_jpeg, find_in_directory, convert_jp2_to_jpeg

app = Flask(__name__, template_folder='Templates')


@app.route('/')
def index():
    return render_template('index.html')


def get_files(path):
    files = []
    try:
        for entry in os.listdir(path):
            # allow only image files and directories
            if (not entry.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.tif', '.xml','jp2'))
                    and not os.path.isdir(os.path.join(path, entry))):
                continue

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

    # Vérifiez si le format est TIFF
    if image_path.lower().endswith('.tif') or image_path.lower().endswith('.tiff'):
        # Convertissez le fichier TIFF en JPEG
        image_data = convert_tiff_to_jpeg(image_path)
        mimetype = 'image/jpeg'
    elif image_path.lower().endswith('.jp2'):
        # Convertissez le fichier JP2 en JPEG
        image_data = convert_jp2_to_jpeg(image_path)
        mimetype = 'image/jpeg'
    else:
        # Lisez les données binaires de l'image
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
        mimetype, _ = mimetypes.guess_type(image_path)

    # Convertir les données d'image en base64
    image_base64 = base64.b64encode(image_data).decode('utf-8')

    return {'image': image_base64, 'mimetype': mimetype}

    # return send_file(image_path, mimetype=mimetype)


def find_mets(path, filename):
    print("looking in", path)

    # Cherche dans le dossier path
    mets_path = find_in_directory(path, filename, "mets", ["xml"])

    # Si non trouvé, remonte d'un niveau dans la hiérarchie des fichiers
    if not mets_path:
        parent_path = os.path.dirname(path)
        print("looking in", parent_path)
        mets_path = find_in_directory(parent_path, filename, "mets", ["xml"])

    return mets_path


@app.route('/find_mets', methods=['POST'])
def find_mets_route():
    path = request.form.get('path')
    filename = request.form.get('filename')
    mets_path = find_mets(path, filename)

    if mets_path:
        return jsonify({'mets_path': mets_path})
    else:
        return jsonify({'error': 'METS file not found'})


cache_mets_path_mets: Dict[str, METS] = {}


@app.route('/parse_mets', methods=['POST'])
def parse_mets_route():
    mets_path = request.form.get('mets_path')

    if mets_path in cache_mets_path_mets:
        mets = cache_mets_path_mets[mets_path]
    else:
        mets = METS(mets_path)
        mets.parse()
        cache_mets_path_mets[mets_path] = mets
        cache_mets_id_mets[mets.label] = mets

    return jsonify({'mets_label': mets.label,
                    'nb_alto': len(mets.filesALTO)})


cache_mets_id_mets: Dict[str, METS] = {}


@app.route('/METSALTO_get_info', methods=['POST'])
def METSALTO_get_info():
    label = request.form.get('label')
    imageName = request.form.get('imageName')
    mets = cache_mets_id_mets[label]
    print("imageName", imageName, mets.filesImages)
    titleSectionlist:  List[List[TextBlock | GraphicalElement]]
    articlesHEAD_BODY:List[Tuple[List[TextBlock | GraphicalElement], List[TextBlock | GraphicalElement]]]
    pageWidth: int
    pageHeight: int
    titleSectionlist, articlesHEAD_BODY, pageWidth, pageHeight = mets.getHighLevelArticlesAndTitleSectionOfImage(
        imageName)
    if len(titleSectionlist) == 0:
        print("Warning, no title section found, error file name ", imageName," ? Trying replacing the T by 'X'")
        imageName = imageName.replace("T","X")
        titleSectionlist, articlesHEAD_BODY, pageWidth, pageHeight = mets.getHighLevelArticlesAndTitleSectionOfImage(
            imageName)
        if len(titleSectionlist)==0:
            print("NOT Found title section with T replaced")

    # browse to used to_dict() method on TextBlock and GraphicalElement
    # to convert them to a dictionary
    titleSectionlist = [[elem.to_dict() for elem in lst] for lst in titleSectionlist]
    articlesHEAD_BODY = [([elem.to_dict() for elem in lst[0]], [elem.to_dict() for elem in lst[1]],lst[2]) for lst in articlesHEAD_BODY]

    return jsonify({'titleSectionlist': titleSectionlist,
                    'articlesHEAD_BODY': articlesHEAD_BODY,
                    "image_size": {'width': pageWidth, 'height': pageHeight}
                    })


if __name__ == '__main__':
    app.run(debug=True)
