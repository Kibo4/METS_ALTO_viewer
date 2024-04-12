import os
from io import BytesIO
from typing import List

from PIL import Image
def convert_tiff_to_jpeg(tiff_path):
    # Ouvrez le fichier TIFF
    with Image.open(tiff_path) as img:
        # Convertissez l'image en JPEG
        jpeg_data = BytesIO()
        img.convert('RGB').save(jpeg_data, format='JPEG')
        return jpeg_data.getvalue()

def convert_jp2_to_jpeg(jp2_path):
    # Ouvrez le fichier JP2
    with Image.open(jp2_path) as img:
        # Convertissez l'image en JPEG
        jpeg_data = BytesIO()
        img.convert('RGB').save(jpeg_data, format='JPEG')
        return jpeg_data.getvalue()

def find_in_directory(directory: str, filename: str, keyword: str, extensions: List[str]):
    """

    :param directory: the path of the directory to find the mets
    :param filename: the name of the original file
    :param keyword: the keyword to seek in files
    :param extensions: a list of possible extension, (xml for mets and alto)
    :return:
    """
    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in extensions):
                if keyword.lower() in file.lower():
                    return os.path.join(root, file)

    # if there is a folder named "toc" in the current directory, we will look for the mets file in it (call find_in_directory again)
    if "toc" in os.listdir(directory):
        return find_in_directory(os.path.join(directory, "toc"), filename, "", extensions)
    return None