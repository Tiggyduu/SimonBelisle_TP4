from maya import cmds
from maya import mel

def create_shelf():
    shelf_name = "UV_Tool"
    top_shelf = mel.eval("$tmp = $gShelfTopLevel")

    if cmds.shelfLayout(shelf_name, exists=True):
        buttons = cmds.shelfLayout(shelf_name, query=True, childArray=True) or []
        for button in buttons:
            cmds.deleteUI(button)
    else:
        shelf_name = cmds.shelfLayout(shelf_name, parent=top_shelf)

    cmds.shelfButton(
        parent=shelf_name,
        label="UV Tool",
        annotation="Create UV",
        image1="uv.png",
        imageOverlayLabel="UV",
        command="import uv_tool.main; uv_tool.main.main()",
        sourceType="python",
    )
