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
            data: { path: path },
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
                children: []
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
                }
            }
        });

        // Gère l'événement de clic sur un élément de l'arbre
        $('#explorer').on('select_node.jstree', function (e, data) {
            var selectedNode = data.node;
            // Ajoutez ici la logique pour charger et afficher le contenu du fichier
            $('#content').text('Contenu de ' + selectedNode.text);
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
});
