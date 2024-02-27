// static/script.js


$(document).ready(function () {
    function showLoader() {
        $('#loader').show();
    }

    function hideLoader() {
        $('#loader').hide();
    }

    function loadExplorer() {
        showLoader();

        var path = $('#pathInput').val();
        console.log('Chemin du répertoire sélectionné : ' + path);

        $.ajax({
            url: '/get_files',
            method: 'POST',
            data: {path: path},
            success: function (data) {
                renderExplorer(data);
                hideLoader();
            },
            error: function (error) {
                console.error('Erreur lors de la récupération des fichiers : ' + error);
                hideLoader();
            }
        });
    }

    function renderExplorer(files) {
        $('#explorer').jstree('destroy'); // Détruit le jsTree existant

        function convertToJsTreeData(file) {
            var jsTreeItem = {
                id: file.id, // L'id peut être utile pour d'autres fonctionnalités de jsTree
                text: file.name,
                children: [],
                //disabled if file is a xml file
                state: {
                    disabled: file.name.split('.').pop() === 'xml' || file.children
                }
            };

            if (file.children) {
                file.children.forEach(function (child) {
                    jsTreeItem.children.push(convertToJsTreeData(child));
                });
            }

            return jsTreeItem;
        }

        var jsTreeData = files.map(convertToJsTreeData);

        $('#explorer').jstree({
            'core': {
                'data': jsTreeData,
                'themes': {
                    'icons': false // Désactive les icônes par défaut de jsTree
                },

            },
            'plugins': ['sort', 'types'],
            'sort': function (a, b) {
                return this.get_text(a) > this.get_text(b) ? 1 : -1;
            }
        });

        // Gère l'événement de clic sur un élément de l'arbre
        $('#explorer').on('select_node.jstree', function (e, data) {
            var selectedNode = data.node;
            // Ajoutez ici la logique pour charger et afficher le contenu du fichier
            $('#contentText').text('Contenu de ' + selectedNode.text);
        });

        $('#explorer').on('changed.jstree', function (e, data) {
            var selectedNode = data.node;
// Modifiez la ligne suivante dans la fonction loadViewer
            var path = selectedNode.parents.reverse().map(function (parentId) {
                var parentNode = $('#explorer').jstree('get_node', parentId);
                return parentNode.text;
            }).join('/');
            var fileName = selectedNode.text;
            loadViewer(path, fileName);
        });
    }

    // Cache le loader au démarrage
    hideLoader();

    $('#loadButton').click(function () {
        loadExplorer();
    });

    // Gère l'appui sur la touche "Enter" dans le champ de saisie du chemin
    $('#pathInput').keypress(function (e) {
        if (e.which === 13) {
            loadExplorer();
        }
    });

    function loadViewer(path, fileName) {
        console.log('loadViewer called with path:', path, 'and fileName:', fileName);
        showLoader();
        var userPath = $('#pathInput').val(); // Récupérez le chemin saisi par l'utilisateur

        // Reconstruisez le chemin complet en fonction de la hiérarchie des fichiers
        var imageUrl = userPath + '/' + path + '/' + fileName;
        $.ajax({
            url: '/get_image',  // Endpoint côté serveur pour récupérer l'image
            method: 'POST',
            responseType: 'image', // Indiquez le type de réponse attendu
            data: {path: userPath + path, fileName: fileName},
            success: function (data) {
                hideLoader();
                initializeOpenSeadragon(data, userPath + "/" + path, fileName);
            },
            error: function () {
                console.error('Erreur lors du chargement de l\'image : ' + imageUrl);
                hideLoader();
            }
        });


    }


});
