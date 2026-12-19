import os
import maya.cmds as cmds

from uv_tool import ui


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
        ui.error("Unsupported file format. Please select an .fbx or .obj file.", tool_window)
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
    if not meshes:
        ui.error("Select at least one mesh.", tool_window)
        return

    # Vérifie la géométrie avant de toucher aux UVs
    non_manifold, ngons = check_geometry(meshes)
    # S'il y a des non-manifold geometries
    if non_manifold:
        # Affiche le nombre de géométries non-manifold et demande de les corriger pour générer les UVs (impossible de faires les UVs sinon)
        ui.error(f"{len(non_manifold)} non-manifold geometries detected. Fix it before generating UVs.", tool_window)
        return

    # S'il y a des ngons
    if ngons:
        # Demande si on continue ou non (les Uvs peuvent être fait quand même)
        choice = ui.ask_choice(f"{len(ngons)} n-gon(s) detected. Generate UVs anyway?", ["Continue", "Cancel"], title="N-Gons Detected", parent=tool_window)
        if choice != "Continue":
            return

    # layout_mode est "per object" par défaut
    layout_mode = "Per Object"
        # Demande le layout s'il y a plusieurs meshes séllectionnés
    if len(meshes) > 1:
        choice = ui.ask_choice("How do you want to lay out multiple meshes?", ["Per Object", "Stacked"], title="UV Layout", parent=tool_window)
        if choice is None:
            return
        layout_mode = choice

    # Génère les UVs automatiques
    cmds.select(meshes, replace=True)
    cmds.polyAutoProjection(meshes, lm=0, pb=0, ibd=1, cm=0, l=2, sc=1, o=1, p=6, ps=0.2, ws=0)

    # Applique le layout selon le choix
    if layout_mode == "Stacked":
        cmds.u3dLayout(meshes, res=1024, rtf=True)
    else:
        for mesh in meshes:
            cmds.u3dLayout(mesh, res=1024)

    # Met à jour l'affichage de sélection
    tool_window.update_selected_mesh()


def get_texel_density(tool_window):
    # Uses tool_window.get_target_meshes() and ui.error(...)
    return None


def set_texel_density(tool_window):
    # Uses tool_window.get_target_meshes() and ui.error(...)
    pass
