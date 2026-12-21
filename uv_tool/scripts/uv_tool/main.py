from uv_tool import ui
from uv_tool import uv_generator

tool_window = None

def on_browse():
    if tool_window is not None:
        tool_window.on_browse_clicked()


def on_import():
    if tool_window is None:
        return
    uv_generator.import_mesh(tool_window)


def on_refresh():
    if tool_window is None:
        return
    tool_window.refresh_scene_meshes()
    tool_window.update_selected_mesh()


def on_generate():
    print("hey")
    uv_generator.generate_uvs(tool_window)


def on_get_texel():
    uv_generator.get_texel_density(tool_window)


def on_set_texel():
    uv_generator.set_texel_density(tool_window)


def on_export():
    if tool_window is None:
        return
    uv_generator.export_mesh(tool_window)


def main():
    global tool_window

    if tool_window is not None:
        tool_window.close()
        tool_window.deleteLater()
        tool_window = None

    tool_window = ui.UVToolWindow()
    tool_window.build_ui()
    tool_window.update_live_selection()
    tool_window.update_live_meshes()

    # Met le ui au milieu de la fenêtre maya
    tool_window.adjustSize()
    maya = tool_window.parent().geometry()
    x = maya.center().x() - tool_window.width() // 2
    y = maya.center().y() - tool_window.height() // 2
    tool_window.move(x, y)

    tool_window.mesh_list.itemSelectionChanged.connect(tool_window.on_list_selection_changed)
    tool_window.browse.clicked.connect(on_browse)
    tool_window.import_button.clicked.connect(on_import)
    tool_window.refresh_button.clicked.connect(on_refresh)
    tool_window.generate.clicked.connect(on_generate)
    tool_window.get_texel.clicked.connect(on_get_texel)
    tool_window.set_texel.clicked.connect(on_set_texel)
    tool_window.export_button.clicked.connect(on_export)

    tool_window.show()