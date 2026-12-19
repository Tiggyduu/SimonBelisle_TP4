from uv_tool import ui, uv_generator


tool_window = None


def on_browse():
    if tool_window is not None:
        tool_window.on_browse_clicked()


def on_refresh():
    if tool_window is not None:
        tool_window.refresh_scene_meshes()


def on_generate():
    print("hey")
    uv_generator.generate_uvs(tool_window)


def on_get_texel():
    uv_generator.get_texel_density(tool_window)


def on_set_texel():
    uv_generator.set_texel_density(tool_window)


def main():
    global tool_window

    if tool_window is not None:
        tool_window.close()

    tool_window = ui.UVToolWindow()

    tool_window.build_ui()

    tool_window.browse.clicked.connect(on_browse)
    tool_window.refresh_button.clicked.connect(on_refresh)
    tool_window.generate.clicked.connect(on_generate)
    tool_window.get_texel.clicked.connect(on_get_texel)
    tool_window.set_texel.clicked.connect(on_set_texel)

    tool_window.show()


main()