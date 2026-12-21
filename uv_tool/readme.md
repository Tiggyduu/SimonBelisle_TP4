FONCTIONNEMENT :

UV Tool permet de générer des UV rapidement et les exporter à la résolution de votre choix. Vous pouvez générer des UVs sur chaque objets sélectionnés ou créer une seule UV sheet avec toous les objets. Il est possible de get la texel density d'un objet pour la set sur une autre, vous permettant de créer des uv uniforme sur une groupe de mesh. Les explicatiosn suivantes donnent davantages d'information sur le fonctionnement de l'outil :

Selection :
La section sélection en haut de l'outil indiuqe quel(s) éléments sont présentement sélectionnés. Si vous sélectionnez plusieurs objets, vous pouvez le nombre exact de mesh dans votre sélection.

File path :
La section File path vous permet d'importer un fichier FBX ou OBJ. Utiliser le bouton browse pour ouvrir l'explorateur de fichier et appuyer sur le bouton import pour ouvrir votre mesh dans votre scène actuelle ou une nouvelle scène maya.

Scene mesh :
Cette Section montre les éléments présent dans votre scène maya à tout moment. Il est possible de l'utilisée pour sélection les meshes dans la scène, sinon, elle sert à montrer les meshes présent sur lesquels les UVs peuvent être créer (contrairement à l'outliner qui montre tous les objets maya). Le bouton refresh permet de refresh au besoin, mais le live edit devrait s'en charger dans 99% des cas.

Generate UVs :
Ce bouton permet de créer les UVs sur le(s) objet(s) sélectionné(s). Vous avez l'option de créer des UVs per object (une UV sheet par mesh) ou stacked (une UV sheet pour tous les meshes). Ce bouton lance aussi une vérification sur vos meshes pour s'assurer qu'il n'y a pas de géométrie non-manifold ou de n-gones. Vous pouvez générer des UVs sur une géométrie contenant des n-gones, maisi l vous sera impossible d'en générer sur une géométrie non-manifold. Les UVs sont toujours placé de façon automatique sur leur UV sheet.

Get texel density :
Ce bouton prend la texel de density pour pouvoir l'appliquer sur un autre mesh. Si plusieurs objets sont sélectionnés, le mesh avec le plus long edge sera sélectionné comme référence pour éviter que vos UVs dépassent de leur UV sheet lorsque la texel density sera modifiée avec le bouton set. Il est tout à fait possible de sélectionné manuellement un autre mesh pour prendre sa texel density si vous préferrez.

Set texel density :
Ce bouton permet d'appliquer la density de texel prélevée avec le bouton get. Les UVs seront de nouveau placé de façon automatique sur leur UV sheet.

Resolution :
Vous pouvez choisir la résolution de vos UV sheet grace au menu déroulant, ou entrer manuellement une valeur.

Export :
Ouvre la fenêtre d'exportation lorsque vous avez complété votre travail.

INSTALLATION :
1. Fermez la/ fenêtre(s) Maya ouverte(s).
2. Ajoutez uv_tool.mod et le dossier uv_tool dans le dossier modules de maya.
    -> Le chemin devrait ressembler à ceci : Documents\maya\*votre version de maya*\modules.
    -> Si le dossier modules n'existe pas déjà, créez un dossier nommé "modules" et ajoutez le module uv_tool à l'intérieur.
3. Lancer Maya et vérifiez vos shelves. Une nouvelle shelf nommée "UV Tool" devrait être apparue.
4. Dans cette nouvelle shelf, cliquez sur l'icon de l'outil pour l'ouvrir et l'utiliser.
5. Utilisez l'outil ;)