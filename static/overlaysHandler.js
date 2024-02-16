function loadOverlaysAndInfo(osdViewer) {
    // var overlayElement = $('<div>').attr('id', 'runtime-overlay').addClass('highlight');


    displayOverlay(osdViewer, "INFO1", "article", 0.3, 0.7, 0.3, 0.25)
    displayOverlay(osdViewer, "INFO2", "article", 0.1, 0.1, 0.15, 0.5)
}

/**
 *
 * @param osdViewer :OpenSeadragon.Viewer
 * @param contentOverlayInfo :string
 * @param classType :string
 * @param x :number
 * @param y :number
 * @param width :number
 * @param height :number
 */
function displayOverlay(osdViewer, contentOverlayInfo, classType, x, y, width, height) {
    var elt = document.createElement("div");
    elt.id = "runtime-overlay";
    elt.classList.add("highlight");
    elt.classList.add(classType);


    var overlayInfo = document.createElement("div");
    overlayInfo.className = "overlay-info-hidden";
    overlayInfo.textContent = contentOverlayInfo; // Ajoutez le texte souhaité ici
    elt.appendChild(overlayInfo);

    osdViewer.addHandler('add-overlay', () => {
        new OpenSeadragon.MouseTracker({
            element: elt,
            clickHandler: e => displayOverlayInfo($(elt).find('.overlay-info-hidden').text()),
            // contextMenuHandler: e => alert('Context menu fired! ' + e.originalEvent.target.id),
        });

    });

    osdViewer.addOverlay({
        element: elt,
        location: new OpenSeadragon.Rect(x, y, width, height)
    });
}

function displayOverlayInfo(info) {
    // Affichez les informations sur l'overlay à droite
    // Vous pouvez personnaliser cette fonction pour afficher les détails spécifiques de l'overlay
    $('#overlayInfo').text(info);
    console.log("DISPLAY INFO")
}

