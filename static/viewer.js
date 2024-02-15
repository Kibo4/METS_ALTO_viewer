// static/viewer.js

function initializeOpenSeadragon(imageData) {
    destroyViewer(); // Utilisez la fonction pour détruire le viewer existant
    console.log("imagedata,",imageData)

    // var previewImage = document.getElementById('preview-image');
    // previewImage.src = 'data:' + imageData.mimetype + ';base64,' + imageData.image;
        var byteCharacters = atob(imageData.image);
    var byteNumbers = new Array(byteCharacters.length);
    for (var i = 0; i < byteCharacters.length; i++) {
        byteNumbers[i] = byteCharacters.charCodeAt(i);
    }
    var byteArray = new Uint8Array(byteNumbers);
    var blob = new Blob([byteArray], { type: imageData.mimetype });

    // Créez une URL pour le Blob
    var imageUrl = URL.createObjectURL(blob);
    console.log(imageUrl)

    // var previewImage = document.getElementById('preview-image');
    // previewImage.src = imageUrl

    // Initialisez OpenSeadragon
    osdViewer = OpenSeadragon({
        id: 'openseadragon-viewer',
        prefixUrl: '/static/images/',
        tileSources: {
            type: "image",
            url: imageUrl
        }
    });
    // Ajoutez la miniature
    var thumbnailCanvas = document.getElementById('thumbnail-canvas');
    var thumbnailFrame = document.getElementById('thumbnail-frame');

    osdViewer.addHandler('open', function () {
        var viewerBounds = osdViewer.viewport.getBounds();
        var viewerWidth = viewerBounds.width;
        var viewerHeight = viewerBounds.height;

        var thumbnailBounds = osdViewer.world.getItemAt(0).getBounds();
        var thumbnailWidth = thumbnailBounds.width;
        var thumbnailHeight = thumbnailBounds.height;

        var scaleWidth = viewerWidth / thumbnailWidth;
        var scaleHeight = viewerHeight / thumbnailHeight;

        var thumbnailView = document.getElementById('thumbnail-view');
        thumbnailView.style.width = viewerWidth + 'px';
        thumbnailView.style.height = viewerHeight + 'px';

        thumbnailFrame.style.width = (viewerWidth / scaleWidth) + 'px';
        thumbnailFrame.style.height = (viewerHeight / scaleHeight) + 'px';
    });

    osdViewer.addHandler('animation', function () {
        var viewerBounds = osdViewer.viewport.getBounds();
        var viewerWidth = viewerBounds.width;
        var viewerHeight = viewerBounds.height;

        var thumbnailBounds = osdViewer.world.getItemAt(0).getBounds();
        var thumbnailWidth = thumbnailBounds.width;
        var thumbnailHeight = thumbnailBounds.height;

        var scaleWidth = viewerWidth / thumbnailWidth;
        var scaleHeight = viewerHeight / thumbnailHeight;

        var thumbnailFrame = document.getElementById('thumbnail-frame');
        thumbnailFrame.style.left = (-osdViewer.viewport.getCenter().x / scaleWidth) + 'px';
        thumbnailFrame.style.top = (-osdViewer.viewport.getCenter().y / scaleHeight) + 'px';
    });
}
function destroyViewer() {
    // Supprimez le viewer existant
    if (typeof  osdViewer !=="undefined") {
        osdViewer.destroy();
    }
}