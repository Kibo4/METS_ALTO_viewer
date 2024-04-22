function loadOverlaysAndInfo(osdViewer, path, fileName) {
    // var overlayElement = $('<div>').attr('id', 'runtime-overlay').addClass('highlight');
    osdViewer.clearOverlays()
    findMetsPath(path, fileName, osdViewer);
    // displayOverlay(osdViewer, "INFO1", "article", 0.3, 0.7, 0.3, 0.25)
    // displayOverlay(osdViewer, "INFO2", "article", 0.1, 0.1, 0.15, 0.5)
}


function findMetsPath(path, fileName, osdViewer) {
    $.ajax({
        url: '/find_mets',
        method: 'POST',
        data: {path: path, filename: fileName},
        success: function (response) {
            if (response.mets_path) {
                // Utilisez response.mets_path pour charger le fichier METS
                console.log('Chemin du fichier METS:', response.mets_path);
                parseMets(response.mets_path, fileName, osdViewer)
            } else {
                console.error('Erreur: METS file not found');
            }
        },
        error: function () {
            console.error('Erreur lors de la recherche du fichier METS');
        }
    });
}

function parseMets(metsPath, fileName, osdViewer) {
    $.ajax({
        url: '/parse_mets',
        method: 'POST',
        data: {mets_path: metsPath},
        success: function (response) {
            if (response.mets_label) {
                // Utilisez response.mets_info pour accéder aux informations du METS
                $('#mets_general_info').html(`Label: ${response.mets_label}, Nombre de fichiers ALTO: ${response.nb_alto}`);
                $('#overlayInfo').html("Chargement...")
                if (response.nb_alto === 0) {
                    console.error("NO ALTO FILE FOUND")
                }
                ask_for_info(response.mets_label, fileName, osdViewer)
            } else {
                console.error('Erreur : Impossible de récupérer les informations du METS');
            }
        },
        error: function () {
            console.error("Erreur lors de l'analyse du fichier METS");
        }
    });
}

function ask_for_info(mets_label, fileName, osdViewer) {
    $.ajax({
        url: '/METSALTO_get_info',
        method: 'POST',
        data: {label: mets_label, imageName: fileName},
        success: function (data) {
            METSALTO_get_info_callback(data, osdViewer)
        },
        error: function () {
            console.error('Erreur lors de la requête METSALTO_get_info');
        }
    });
}

function METSALTO_get_info_callback(data, osdViewer) {
    /* Data received :
        titleHEADINGlist:  List[List[TextBlock | GraphicalElement]]
    articlesHEAD_BODY:List[Tuple[List[TextBlock | GraphicalElement], List[TextBlock | GraphicalElement]]]
               "image_size": {'width': pageWidth, 'height': pageHeight}
     */

    svgPath = osdViewer.svgOverlay()
    disOrHid = function () {
        if ($('#displayOrder').prop('checked')) {
            $("svg").css("visibility", "visible")
        } else {
            $("svg").css("visibility", "hidden")
        }
    }
    disOrHid()
    //make <svg> path hidden when checkbox displayOrder in unchecked, visible otherwise
    $('#displayOrder').change(disOrHid);

    titleSectionlist = data.titleSectionlist
    articlesHEAD_BODY = data.articlesHEAD_BODY


    var imageSize = data.image_size;
    ratio = imageSize.height / imageSize.width

    listpointsTITLESECTION = [] // list of list of points

    headingCount = 0
    titleSectionlist.forEach(function (textBlocks) {
        listPoints = [] // list of points
        orders = []
        idToDisplay = headingCount++
        textBlocks.forEach(function (textBlock) {
            var tbX = textBlock.hpos / imageSize.width;
            var tbY = textBlock.vpos * ratio / imageSize.height;
            var tbWidth = textBlock.width / imageSize.width;
            var tbHeight = textBlock.height * ratio / imageSize.height;
            order = textBlock.order
            displayOverlay(osdViewer, textBlock.content,
                textBlock.type, tbX, tbY, tbWidth, tbHeight,
                textBlock.order, idToDisplay, "TITLE_SECTION");

            pointMiddle = [tbX + tbWidth / 2, tbY + tbHeight / 2]
            console.log("pointMiddle", pointMiddle, "order", order, "textBlock", textBlock)
            if (order) {
                listPoints.push(pointMiddle)
                orders.push(parseInt(order))
            }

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
        // move the order of coordinates to the right order (in orders)
        listPointsInRightOrder = []
        minVal = Math.min(...orders)
        //example orders = [1,3,2]
        //iterate from 1 to len(orders)+1
        if (minVal > 1)
            listPointsInRightOrder.push([0, 0])
        for (i = 0; i < orders.length; i++) {
            index = orders.indexOf(i + minVal)
            listPointsInRightOrder.push(listPoints[index])
        }
        if (listPointsInRightOrder.length > 0)
            listpointsTITLESECTION.push(listPointsInRightOrder)
    });

    listPointsArticles = [] // list of list of points
    //for each article; considering HEAD and BODY
    articleCount = 0
    articlesHEAD_BODY.forEach(function (article) {
        head = article[0]
        body = article[1]
        inSection = article[2]

        idToDisplay = articleCount
        ordersHEAD = []
        pointsBadOrder = []
        head.forEach(function (textBlock) {
            var tbX = textBlock.hpos / imageSize.width;
            var tbY = textBlock.vpos * ratio / imageSize.height;
            var tbWidth = textBlock.width / imageSize.width;
            var tbHeight = textBlock.height * ratio / imageSize.height;
            order = textBlock.order
            typeContainer = "ARTICLE (HEAD) section '" + (inSection)+ "' "
            displayOverlay(osdViewer, textBlock.content,
                textBlock.type, tbX, tbY, tbWidth, tbHeight,
                textBlock.order, idToDisplay, typeContainer);

            pointMiddle = [tbX + tbWidth / 2, tbY + tbHeight / 2]
            if (order) {
                pointsBadOrder.push(pointMiddle)
                ordersHEAD.push(parseInt(order))
            }
        });
        // move the order of coordinates to the right order (in orders)
        listPointsInRightOrder = []
        minVal = Math.min(...ordersHEAD)
        //example orders = [1,3,2]
        //iterate from 1 to len(orders)+1
        // console.log("bad order", ordersBODY, "pointsBadOrder", pointsBadOrder)
        if (minVal > 1)
            listPointsInRightOrder.push([0, 0])
        for (i = 0; i < ordersHEAD.length; i++) {
            index = ordersHEAD.indexOf(i + minVal)
            listPointsInRightOrder.push(pointsBadOrder[index])
        }
        if (listPointsInRightOrder.length > 0)
            listPointsArticles.push(listPointsInRightOrder)

        // BODY
        idToDisplay = articleCount
        ordersBODY = []
        pointsBadOrder = []
        body.forEach(function (textBlock) {
            var tbX = textBlock.hpos / imageSize.width;
            var tbY = textBlock.vpos * ratio / imageSize.height;
            var tbWidth = textBlock.width / imageSize.width;
            var tbHeight = textBlock.height * ratio / imageSize.height;
            order = textBlock.order
            typeContainer = "ARTICLE (BODY)  section '" + (inSection)+ "' "
            displayOverlay(osdViewer, textBlock.content,
                textBlock.type, tbX, tbY, tbWidth, tbHeight,
                textBlock.order, idToDisplay, typeContainer);

            pointMiddle = [tbX + tbWidth / 2, tbY + tbHeight / 2]
            if (order) {
                pointsBadOrder.push(pointMiddle)
                // convert to int  order and push it
                ordersBODY.push(parseInt(order))
            }

        });


        // move the order of coordinates to the right order (in orders)
        listPointsInRightOrder = []
        //min value of ordersBODY
        minVal = Math.min(...ordersBODY)
        //example orders = [1,3,2]
        //iterate from 1 to len(orders)+1
        if (minVal > 1)
            listPointsInRightOrder.push([0, 0])
        for (i = 0; i < ordersBODY.length; i++) {
            index = ordersBODY.indexOf(i + minVal)
            if (index !== -1)
                listPointsInRightOrder.push(pointsBadOrder[index])
            else {
                console.warn("index not found for order ", i, "pointsBadOrder", pointsBadOrder, "ordersBODY", ordersBODY)
            }
        }
        if (listPointsInRightOrder.length > 0)
            listPointsArticles.push(listPointsInRightOrder)


        articleCount++

    });

    circles = d3.select(svgPath.node()).selectAll("circle")
    // display the lines with random color
    listpointsTITLESECTION.forEach(function (points) {
        displayLine(svgPath, circles, points, getRandomColor())
    });
    listPointsArticles.forEach(function (points) {

        displayLine(svgPath, circles, points, getRandomColor())
    });

}

function getRandomColor() {
    var letters = '0123456789ABCDEF';
    var color = '#';
    for (var i = 0; i < 6; i++) {
        color += letters[Math.floor(Math.random() * 16)];
    }
    return color;

}


function displayLine(svgpath, circles, points, color) {
    if (!Array.isArray(points) || points.length === 0) {
        console.error("Invalid points array");
        return;
    }

    // Formater chaque paire de coordonnées avec deux chiffres après la virgule
    const formattedPoints = points.filter(point =>  // Filtrer les points invalides (undefined)
        Array.isArray(point) &&
        point.length === 2 && !isNaN(point[0]) && !isNaN(point[1]))
        .map(point => {
        try {
            if (point.length !== 2 || isNaN(point[0]) || isNaN(point[1])) {
                console.error("Invalid coordinates:", point);
                return "1,1";
            }
        } catch (e) {
            console.error("Invalid coordinates:", point);
            return "1,1";
        }
        return `${point[0].toFixed(2)},${point[1].toFixed(2)}`;

    });

    // Concaténer les coordonnées avec un espace entre chaque paire
    const coordinatesString = formattedPoints.join(" ");
    // Sélectionnez le chemin SVG
    var svgPath = d3.select(svgpath.node());

    // Créez la polyline
    svgPath.append("polyline")
        .attr("points", coordinatesString)
        .attr("stroke-width", 0.007)
        .attr("fill", "none")
        .attr("stroke", color);

// Convertissez les coordonnées en tableau d'objets {x, y}
    var coordinates = coordinatesString.split(" ").map(function (coord) {
        var xy = coord.split(",");
        return {x: parseFloat(xy[0]), y: parseFloat(xy[1])};
    });
    circles = circles.data(circles.data().concat(coordinates), d => d);

// Ajoutez un cercle pour chaque point de la polyline
    circles.enter().append("circle")
        .attr("cx", function (d) {
            return d.x;
        })
        .attr("cy", function (d) {
            return d.y;
        })
        .attr("r", 0.006) // Ajustez le rayon selon vos besoins
        .attr("fill", color)
        .merge(circles); // Couleur du cercle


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
 * @param idToDisplay :number
 * @param typeContainer :string
 */
function displayOverlay(osdViewer, contentOverlayInfo, classType, x, y,
                        width, height,
                        order, idToDisplay, typeContainer) {
    var elt = document.createElement("div");
    elt.id = "runtime-overlay" + (countOverlay++);
    elt.classList.add("highlight");
    elt.classList.add(classType);


    var overlayInfo = document.createElement("div");
    overlayInfo.className = "overlay-info-hidden";
    // fullinfo = "Type: " + classType + "Order"+order+ "<br>" + "Content: " + contentOverlayInfo;
    // info to print with displayid and order and content and type
    fullinfo = "IN " + typeContainer + " " + idToDisplay + ""
    fullinfo += "<br>Order: " + order
    fullinfo += "<br>Type: " + classType
    fullinfo += "<br><br>Content: " + contentOverlayInfo
    overlayInfo.innerHTML = fullinfo;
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

