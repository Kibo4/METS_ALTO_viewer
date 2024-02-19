// static/viewer.js

function initializeOpenSeadragon(imageData,path, fileName) {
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
        },
            // id: 'navigator-viewer', // ID de la vue miniature
            navigatorPosition: 'TOP_RIGHT', // Position de la vue miniature
            navigatorSizeRatio: 0.2, // Ajustez la taille de la vue miniature par rapport à la visionneuse principale
            showNavigator: true // Afficher la vue miniature
    });
    $('#metsLoader').unbind('click');
    $('#metsLoader').click(function () {
            loadOverlaysAndInfo(osdViewer,path, fileName);
         });
}
function destroyViewer() {
    // Supprimez le viewer existant
    if (typeof  osdViewer !=="undefined") {
        osdViewer.clearOverlays();
        osdViewer.destroy();
    }
}