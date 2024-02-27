function loadOverlaysAndInfo(osdViewer,path, fileName) {
    // var overlayElement = $('<div>').attr('id', 'runtime-overlay').addClass('highlight');
    osdViewer.clearOverlays()
    findMetsPath(path,fileName,osdViewer);
    // displayOverlay(osdViewer, "INFO1", "article", 0.3, 0.7, 0.3, 0.25)
    // displayOverlay(osdViewer, "INFO2", "article", 0.1, 0.1, 0.15, 0.5)
}


function findMetsPath(path, fileName,osdViewer) {
    $.ajax({
        url: '/find_mets',
        method: 'POST',
        data: { path: path, filename: fileName },
        success: function (response) {
            if (response.mets_path) {
                // Utilisez response.mets_path pour charger le fichier METS
                console.log('Chemin du fichier METS:', response.mets_path);
                parseMets(response.mets_path,fileName,osdViewer)
            } else {
                console.error('Erreur: METS file not found');
            }
        },
        error: function () {
            console.error('Erreur lors de la recherche du fichier METS');
        }
    });
}

function parseMets(metsPath,fileName,osdViewer) {
    $.ajax({
        url: '/parse_mets',
        method: 'POST',
        data: { mets_path: metsPath },
        success: function (response) {
            if (response.mets_label) {
                // Utilisez response.mets_info pour accéder aux informations du METS
                $('#mets_general_info').html(`Label: ${response.mets_label}, Nombre de fichiers ALTO: ${response.nb_alto}`);
                $('#overlayInfo').html("Chargement...")
                if (response.nb_alto === 0)
                {
                    console.error("NO ALTO FILE FOUND")
                }
                ask_for_ALTO_info(response.mets_label,fileName,osdViewer)
            } else {
                console.error('Erreur : Impossible de récupérer les informations du METS');
            }
        },
        error: function () {
            console.error("Erreur lors de l'analyse du fichier METS");
        }
    });
}

function  ask_for_ALTO_info(mets_label,fileName,osdViewer){
     $.ajax({
        url: '/METSALTO_get_info',
        method: 'POST',
        data: { label: mets_label, imageName: fileName },
        success: function(data) {
            METSALTO_get_info_callback(data,osdViewer)
        },
        error: function () {
            console.error('Erreur lors de la requête METSALTO_get_info');
        }
    });
}

function METSALTO_get_info_callback(data,osdViewer) {
    var textBlocks = data.text_blocks;
    var imageSize = data.image_size;


    // console.log("HEIGHT")
    // console.log(imageSize.height)
    // console.log(textBlocks[39].text_lines[0].vpos)
    ratio = imageSize.height /imageSize.width
    // Boucle sur les blocs de texte
    points = []

    textBlocks.forEach(function (textBlock) {
        var tbX = textBlock.hpos / imageSize.width;
        var tbY = textBlock.vpos*ratio / imageSize.height;
        var tbWidth = textBlock.width / imageSize.width;
        var tbHeight = textBlock.height*ratio / imageSize.height;
        // points += ((tbX + tbWidth / 2).toFixed(2)) + "," + (tbY + tbHeight / 2).toFixed(2) + " ";
        points.push([(tbX + tbWidth / 2), (tbY + tbHeight / 2)]);
        displayOverlay(osdViewer, textBlock.content, textBlock.type, tbX, tbY, tbWidth, tbHeight,textBlock.order);

        // Boucle sur les lignes de texte à l'intérieur du bloc de texte
        // textBlock.text_lines.forEach(function (textLine) {
        //     var tlX = textLine.hpos / imageSize.width;
        //     var tlY = textLine.vpos / imageSize.height;
        //     var tlWidth = textLine.width / imageSize.width;
        //     var tlHeight = textLine.height / imageSize.height;
        //
        //     displayOverlay(osdViewer, textLine.content, 'overlay-TextLine', tlX, tlY, tlWidth, tlHeight);
        // });
    });
    // displayLine(osdViewer,points)


}

function displayLine(osdViewer, points)
{
    if (!Array.isArray(points) || points.length === 0) {
        console.error("Invalid points array");
        return;
    }

    // Formater chaque paire de coordonnées avec deux chiffres après la virgule
    const formattedPoints = points.map(point => {
        if (point.length !== 2 || isNaN(point[0]) || isNaN(point[1])) {
            console.error("Invalid coordinates:", point);
            return "";
        }
        return `${point[0].toFixed(2)},${point[1].toFixed(2)}`;
    });

    // Concaténer les coordonnées avec un espace entre chaque paire
    const coordinatesString = formattedPoints.join(" ");
    svgpath = osdViewer.svgOverlay()
    d3.select(svgpath.node()).append("polyline")
        .attr("points",coordinatesString)
        .attr("stroke-width",0.001)
        .attr("fill","none")
        .attr("stroke","blue")


}

var countOverlay = 0;
/**
 *
 * @param osdViewer :OpenSeadragon.Viewer
 * @param contentOverlayInfo :string
 * @param classType :string
 * @param x :number
 * @param y :number
 * @param width :number
 * @param height :number
 * @param order :number
 */
function displayOverlay(osdViewer, contentOverlayInfo, classType, x, y, width, height,order) {
    var elt = document.createElement("div");
    elt.id = "runtime-overlay"+(countOverlay++);
    elt.classList.add("highlight");
    elt.classList.add(classType);


    var overlayInfo = document.createElement("div");
    overlayInfo.className = "overlay-info-hidden";
    fullinfo = "Type: " + classType + "Order"+order+ "<br>" + "Content: " + contentOverlayInfo;
    overlayInfo.textContent = fullinfo;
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
}

