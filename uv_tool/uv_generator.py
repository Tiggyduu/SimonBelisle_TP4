import os
import maya.cmds as cmds
import maya.mel as mel

from uv_tool import ui

texel_density = None

def import_mesh(tool_window):
    # Récupère le path dans spécifié dans l'outil
    file_path = tool_window.file_path_edit.text().strip()
    # Erreur s'il n'y a pas de path
    if not file_path:
        ui.error("Enter or browse to an FBX or OBJ file.", tool_window)
        return None
    # Erreur si le fichier n'existe pas
    if not os.path.isfile(file_path):
        ui.error(f"File not found: {file_path}", tool_window)
        return None
    # Erreur si c'est pas un FBX ou OBJ
    if os.path.splitext(file_path)[1].lower() not in (".fbx", ".obj"):
        ui.error("Unsupported file format. Please select an FBX or OBJ file.", tool_window)
        return None
    # Demande le mode d'import (nouvelle scène, scène courante ou annuler)
    choice = ui.ask_choice("Import into the current scene or open in a new scene?", ["Current Scene", "New Scene"], title="Import Mode", parent=tool_window)
    if choice is None:
        return None
    # Ouvre une nouvelle scène
    if choice == "New Scene":
        cmds.file(new=True, force=True)
    # Import dans la scène courante
    cmds.file(file_path, i=True, ignoreVersion=True, mergeNamespacesOnClash=False, options="mo=0")
    # Refresh la liste scene meshes et les meshes sélectionnés
    tool_window.refresh_scene_meshes()
    tool_window.update_selected_mesh()
    return


def check_geometry(meshes):
    # Crée deux listes pour stocker les mauvaises géométries (non-manifold et ngons)
    non_manifold = []
    ngons = []
    # Vérifie tous les meshes sélectionnés
    for mesh in meshes:
        objects = cmds.listRelatives(mesh, shapes=True, type="mesh", noIntermediate=True)
        if not objects:
            continue
        # Vérifie chaque objet pour les géométries non-manifold et les ngons
        for object in objects:
            non_manifold_geo = cmds.polyInfo(object, nonManifoldVertices=True, nonManifoldEdges=True)
            if non_manifold_geo:
                non_manifold.extend(non_manifold_geo)
            # Vérifie les faces de chaque objet pour les ngons
            faces = cmds.ls(f"{object}.f[*]", flatten=True)
            if not faces:
                continue
            for face in faces:
                vertices = cmds.polyInfo(face, faceToVertex=True)
                if not vertices:
                    continue
                # Isole les vertices et compte combien il y a
                vertex_count = len(vertices[0].split(":")[1].split())
                # Si le nombre de vertices est supérieur à 4, c'est un ngon
                if vertex_count > 4:
                    ngons.append(face)

    return non_manifold, ngons


def generate_uvs(tool_window):
    # Récupère les meshes sélectionnés
    meshes = tool_window.get_target_meshes()
    # Si rien n'est sélectionné
    if not meshes:
        ui.error("Select at least one mesh.", tool_window)
        return
    # Vérifie les géométries non-manifold et les n-gons
    non_manifold, ngons = check_geometry(meshes)
    # C'est impossible de générer des UVs sur une géométrie non-manifold
    if non_manifold:
        ui.error(f"{len(non_manifold)} Non-manifold geometry detected. Fix it before generating UVs.", tool_window)
        return
    # Demande à l'utilisateur s'il veut générer les Uvs malgré les n-gons
    if ngons:
        choice = ui.ask_choice(f"{len(ngons)} n-gon(s) detected. Generate UVs anyway?", ["Continue", "Cancel"], title="N-Gons Detected", parent=tool_window)
        if choice != "Continue":
            return
    # Per object par défaut
    layout_mode = "Per Object"
    # Demande la préférence de layout s'il y a plusieurs meshes
    if len(meshes) > 1:
        choice = ui.ask_choice("How do you want to lay out multiple meshes?", ["Per Object", "Stacked"], title="UV Layout", parent=tool_window)
        if choice is None:
            return
        layout_mode = choice
    # Permet de faire un ctrl+z pour annuler les UVs
    cmds.undoInfo(openChunk=True)
    # Utiliser un try permet d'avoir un except pour afficher un message d'erreur s'il y a un problème
    try:
        # Génère les UVs de chaque mesh individuellement
        for mesh in meshes:
            cmds.select(mesh, replace=True)
            # Commande pour générer les UVs automatiquement
            cmds.polyAutoProjection(mesh, lm=0, pb=0, ibd=1, cm=0, l=2, sc=1, o=1, p=6, ps=0.2, ws=0)
        # Fait des UVs pour chaque mesh individuellement
        if layout_mode == "Per Object":
            for mesh in meshes:
                cmds.select(mesh, replace=True)
                cmds.select(cmds.polyListComponentConversion(mesh, toUV=True), replace=True)
                # Commande MEL parce que faire la layout avec python causait des problèmes :(
                mel.eval("u3dLayout -res 1024;")
        else:
            # Fait un UV avec tous les meshes sélectionnés
            cmds.select(meshes, replace=True)
            cmds.select(cmds.polyListComponentConversion(meshes, toUV=True), replace=True)
            mel.eval("u3dLayout -res 1024;")
    # Exception donne un texte d'erreur maya dans la varaible error et on peut l'afficher pour l'utilisateur
    except Exception as error:
        ui.error(f"UV generation failed: {error}", tool_window)

    finally:
        # Ferme de ctrl+z
        cmds.undoInfo(closeChunk=True)
        # Re-sélectionne les meshes
        cmds.select(meshes, replace=True)
        tool_window.update_selected_mesh()


def get_texel_density(tool_window):
    global texel_density
    # Récupère les meshes sélectionnés
    meshes = tool_window.get_target_meshes()
    # Erreur s'il n'y a pas de sélection
    if not meshes:
        ui.error("Select at least one mesh.", tool_window)
        return
    # Trouve le mesh avec la plus grande surface
    try:
        target_mesh = None
        largest_area = 0

        for mesh in meshes:
            area = cmds.polyEvaluate(mesh, area=True)

            if area > largest_area:
                largest_area = area
                target_mesh = mesh

        # Sélectionne le mesh de référence
        cmds.select(target_mesh, replace=True)
        # Récupère la texel density avec la commande MEL
        texel_density = mel.eval("texGetTexelDensity(1024)")
    except Exception as error:
        # Reset la texel_density au cas où
        texel_density = None
        ui.error(f"Get texel density failed: {error}", tool_window)

    finally:
        # Restaure la sélection des meshes
        cmds.select(meshes, replace=True)
        tool_window.update_selected_mesh()


def set_texel_density(tool_window):
    global texel_density
    # Vérifie qu'une texel density a été récupérée
    if texel_density is None:
        ui.error("Get texel density before setting it.", tool_window)
        return
    # Récupère les meshes sélectionnés
    meshes = tool_window.get_target_meshes()
    # Erreur s'il n'y a pas de sélection
    if not meshes:
        ui.error("Select at least one mesh.", tool_window)
        return
    # Try parce que ça permet d'afficher une erreur s'il y en a une
    try:
        # Sélectionne les UVs des meshes
        cmds.select(meshes, replace=True)
        cmds.select(cmds.polyListComponentConversion(toUV=True), replace=True)
        # Applique la texel density
        mel.eval(f"texSetTexelDensity {texel_density} 1024;")
        # Re-layout UVs après avoir appliqué la texel density
        mel.eval("u3dLayout -res 1024;")
    # Permet d'afficher l'erreur s'il y en a une
    except Exception as error:
        ui.error(f"Set texel density failed: {error}", tool_window)

    finally:
        # Restaure la sélection des meshes
        cmds.select(meshes, replace=True)
        tool_window.update_selected_mesh()


def export_mesh(tool_window):
    # Récupère la résolution sélectionnée
    resolution = int(tool_window.resolution.currentText())

    # Re-layout les UVs selon la résolution
    mel.eval(f"u3dLayout -res {resolution};")

    # Ouvre la fenêtre d'export Maya
    cmds.fileDialog2(fileMode=0, caption="Export Mesh", dialogStyle=2, fileFilter="FBX Files (*.fbx);;OBJ Files (*.obj)")