from io import BytesIO

from PIL import Image
def convert_tiff_to_jpeg(tiff_path):
    # Ouvrez le fichier TIFF
    with Image.open(tiff_path) as img:
        # Convertissez l'image en JPEG
        jpeg_data = BytesIO()
        img.convert('RGB').save(jpeg_data, format='JPEG')
        return jpeg_data.getvalue()