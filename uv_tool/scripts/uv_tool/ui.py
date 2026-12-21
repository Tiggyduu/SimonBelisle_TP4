from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QListWidget,
    QAbstractItemView,
    QFileDialog,
    QMessageBox,
    QComboBox,
)
from shiboken6 import wrapInstance

import maya.cmds as cmds
from maya import OpenMayaUI as omui


def get_maya_window():
    main_window = omui.MQtUtil.mainWindow()
    if main_window is None:
        return None
    return wrapInstance(int(main_window), QWidget)


class UVToolWindow(QWidget):

    def __init__(self, parent=None):
        if parent is None:
            parent = get_maya_window()
        super().__init__(parent)
        self.setWindowFlags(Qt.Window)


    def build_ui(self):
        self.setWindowTitle("UV Helper Tool")
        self.setMinimumWidth(400)
        # Crée le main layout
        self.layout = QVBoxLayout(self)
        # Ajoute chaque section avec un fonction spécifique
        self.selected_mesh()
        self.file_path()
        self.scene_meshes()
        self.uv_actions()
        self.export_options()

        # Va remplir la section scene_meshes
        self.refresh_scene_meshes()
        # Mets à jour le label qui affiche le mesh sélectionné
        self.update_selected_mesh()


    # Section selected mesh
    def selected_mesh(self):
        # Crée un group box pour la sélection
        selected_group = QGroupBox("Selection")
        # Crée le layout dans le group box
        selected_layout = QHBoxLayout(selected_group)
        # Ajoute le label
        self.selected_label = QLabel("Current selected mesh")
        # Ajoute le label au layout
        selected_layout.addWidget(self.selected_label)
        # Ajotue le group et son contenu dans le main layout
        self.layout.addWidget(selected_group)

        # Les commentaires de cette fonction sont généralement applicables pour les fonction ci-dessous


    # Section file path
    def file_path(self):
        file_group = QGroupBox("File Path")
        file_layout = QGridLayout(file_group)
        # Donne l'option d'entrer le path par texte
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("File path...")
        # Lance la rechercher sur l'oridnateur pour trouver un fbx ou obj
        self.browse = QPushButton("Browse")
        self.browse.setFixedWidth(75)
        # Importe le fichier indiqué (collé ou choisi via Browse)
        self.import_button = QPushButton("Import")
        self.import_button.setMinimumHeight(28)

        file_layout.addWidget(self.file_path_edit, 0, 0)
        file_layout.addWidget(self.browse, 0, 1)
        file_layout.addWidget(self.import_button, 1, 0, 1, 2)
        self.layout.addWidget(file_group)


    # Sert à récupérer tous les meshes dans la scène et retourne un liste
    def find_mesh(self):
        # Récupère les shapes de mesh visibles (ignore groupes, caméras, etc.)
        meshes = cmds.ls(type="mesh", long=False, noIntermediate=True)
        if not meshes:
            return None
        # Récupère les parents (noms d'objets plus lisibles pour l'UI)
        objects = cmds.listRelatives(meshes, parent=True, fullPath=False)
        if not objects:
            return None
        # Tri la liste et retire les doubles au besoin
        return sorted(set(objects))


    # Ajoute la section pour afficher tous les meshes dans la scène
    def scene_meshes(self):
        meshes_group = QGroupBox("Scene Meshes")
        meshes_layout = QVBoxLayout(meshes_group)

        self.refresh_button = QPushButton("Refresh")
        meshes_layout.addWidget(self.refresh_button)

        self.mesh_list = QListWidget()
        self.mesh_list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        # Déplacé dans main.py pour garder ui.py sans connexion de signaux

        meshes_layout.addWidget(self.mesh_list)
        self.layout.addWidget(meshes_group, stretch=1)


    # Les différent boutons
    def uv_actions(self):
        self.generate = QPushButton("Generate UVs")
        self.generate.setMinimumHeight(32)
        self.layout.addWidget(self.generate)

        texel_layout = QGridLayout()

        self.get_texel = QPushButton("Get texel density")
        self.get_texel.setMinimumHeight(32)

        self.set_texel = QPushButton("Set texel density")
        self.set_texel.setMinimumHeight(32)

        # Deux colonnes de largeur égale
        texel_layout.addWidget(self.get_texel, 0, 0)
        texel_layout.addWidget(self.set_texel, 0, 1)

        texel_layout.setColumnStretch(0, 1)
        texel_layout.setColumnStretch(1, 1)

        self.layout.addLayout(texel_layout)


    def refresh_scene_meshes(self):
        # blockSignals empêche de changer la sélection 
        # > (pas nécessaire dans mon code, mais apparemment utile si j'avais un scriptjob qui appelait la fonction)
        self.mesh_list.blockSignals(True)
        # Vide la liste existante et ajoute les meshes trouver par find_mesh() dans une nouvelle liste
        self.mesh_list.clear()
        meshes = self.find_mesh()
        # Vérifie que meshes n'est pas vide
        if meshes:
            self.mesh_list.addItems(meshes)
        # Reset le blockSignals
        self.mesh_list.blockSignals(False)


    def update_selected_mesh(self):
        # Prend la sélection dans maya
        selection = cmds.ls(selection=True, type="transform")

        if not selection:
            # Si rien n'est sélectionné, on affiche None
            self.selected_label.setText("Current selected mesh : None")
            return
        # Vérifie s'il y a plusieurs sélections
        if len(selection) == 1:
            # Afficher la sélection
            self.selected_label.setText(f"Current selected mesh : {selection[0]}")
        else:
            # Affiche la sélecton avec le nombre total de sélection (-1 parce que le premier est affiché)
            self.selected_label.setText(f"Current selected mesh: {selection[0]} (+{len(selection) - 1} more...)")


    def get_target_meshes(self):
        # Récupère la sélection dans la liste de l'outil
        selected_items = [item.text() for item in self.mesh_list.selectedItems()]
        # Vérifie si la sélection est vide
        if selected_items:
            return selected_items
        # Si la sélection est vide, on retourne la sélection actuelle dans maya
        selection = cmds.ls(selection=True, type="transform")
        # Sinon on retourne None
        if not selection:
            return None

        return selection


    def on_browse_clicked(self):
        # Permet de trouver des fichiers FBX ou OBJ sur l'ordinateur
        start_dir = self.file_path_edit.text().strip()
        file_path, _ = QFileDialog.getOpenFileName(self, "Select FBX or OBJ", start_dir, "FBX & OBJ Files (*.fbx *.obj);;FBX Files (*.fbx);;OBJ Files (*.obj);;All Files (*.*)",)
        if file_path:
            self.file_path_edit.setText(file_path)


    def on_list_selection_changed(self):
        # Récupère les nomsdans la liste de l'outil
        selected_names = [item.text() for item in self.mesh_list.selectedItems()]
        # Vérifie si les noms existent encore dans la scène (au cas où la scène n'a pas été refesh)
        existing = [name for name in selected_names if cmds.objExists(name)]
        if existing:
            # Remplace la sélection maya par la liste
            cmds.select(existing, replace=True)
        else:
            # Vide la sélection Maya quand plus rien n'est coché dans la liste
            cmds.select(clear=True)
        # Met à jour le label de la sélection actuelle
        self.update_selected_mesh()


    def export_options(self):
        from PySide6.QtGui import QIntValidator

        export_layout = QGridLayout()
        resolution_label = QLabel("Resolution :")
        # Menu de résolution qui permet d'avoir un dropdown et entrer une valeur manuellement
        self.resolution = QComboBox()
        self.resolution.setEditable(True)
        self.resolution.setValidator(QIntValidator(1, 16384, self.resolution))
        self.resolution.addItems(["256", "512", "1024", "2048", "4096", "8192"])
        self.resolution.setCurrentText("1024")
        self.resolution.setMinimumWidth(116)

        def on_resolution_changed():
            # Doit strip parce que le QComboBox donne un texte
            resolution_value = self.resolution.currentText().strip()
            if not resolution_value:
                return
            try:
                value = int(resolution_value)
            except ValueError:
                optimal = False
            else:
                # Vérifie si la valeur est un power of two
                optimal = value > 0 and (value & (value - 1)) == 0
            # Affiche un message d'erreur si la résolution n'est pas optimale (mais c'est possible de continuer)
            if not optimal:
                error("Resolution is not a power of two (not optimal, but you can still export).", parent=self)

        # Vérifie si la valeur a changée pour vérifier la nouvelle valeur
        line_edit = self.resolution.lineEdit()
        if line_edit is not None:
            line_edit.editingFinished.connect(on_resolution_changed)

        # Résolution
        resolution_widget = QWidget()
        resolution_layout = QHBoxLayout(resolution_widget)
        resolution_layout.setContentsMargins(0, 0, 0, 0)
        resolution_layout.setSpacing(5)
        # Met le ui de résolution au centre
        resolution_layout.addStretch(1)
        resolution_layout.addWidget(resolution_label)
        resolution_layout.addWidget(self.resolution)
        resolution_layout.addStretch(1)
        # Bouton export
        self.export_button = QPushButton("Export")
        self.export_button.setMinimumHeight(32)
        # Sépare en deux colomne pour matcher avec le bouton get et set
        export_layout.addWidget(resolution_widget, 0, 0)
        export_layout.addWidget(self.export_button, 0, 1)
        export_layout.setColumnStretch(0, 1)
        export_layout.setColumnStretch(1, 1)

        self.layout.addLayout(export_layout)


    def update_live_selection(self):
        self.update_selection_scriptjob = cmds.scriptJob(event=["SelectionChanged", self.update_selected_mesh], protected=True)

    def update_live_meshes(self):
        self.mesh_scriptjobs = [
            cmds.scriptJob(event=["DagObjectCreated", self.refresh_scene_meshes], protected=True),
            cmds.scriptJob(event=["NameChanged", self.refresh_scene_meshes], protected=True),
            cmds.scriptJob(event=["SceneOpened", self.refresh_scene_meshes], protected=True),
            cmds.scriptJob(event=["NewSceneOpened", self.refresh_scene_meshes], protected=True),
        ]

    def closeEvent(self, event):
        job_ids = []
        for attr in ("update_selection_scriptjob", "update_meshes_scriptjob", "selection_job"):
            job_id = getattr(self, attr, None)
            if job_id is not None:
                job_ids.append(job_id)
        job_ids.extend(getattr(self, "mesh_scriptjobs", []))

        for job_id in job_ids:
            if cmds.scriptJob(exists=job_id):
                cmds.scriptJob(kill=job_id, force=True)
        event.accept()


def error(message, parent=None):
    # Print des messages en paramètre
    if parent is None:
        parent = get_maya_window()
    QMessageBox.warning(parent, "Warning", str(message))


def ask_choice(message, options, title="Choice", parent=None):
    if parent is None:
        parent = get_maya_window()
    # Crée le UI de la choice box
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(str(message))
    box.setIcon(QMessageBox.Question)
    # Crée une liste de bouttons
    buttons = []
    # Ajoute un bouton pour chaque option
    for label in options:
        option = box.addButton(label, QMessageBox.ActionRole)
        buttons.append(option)
    # Ajoute un bouton cancel et oblige le click sur cancel (ou une autre option) pour fermer la box
    cancel = box.addButton(QMessageBox.Cancel)
    box.exec()
    # Récupère le bouton sur lequel l'utilisateur a cliqué
    clicked = box.clickedButton()
    # Vérifie si la boîte a été fermée ou si cancel a été cliqué
    if clicked is None or clicked == cancel:
        return None
    # Retourne le texte de l'option choisie
    return clicked.text()