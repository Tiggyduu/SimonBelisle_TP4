from maya import cmds

def _init_():
    from uv_tool import shelf
    shelf.create_shelf()

if not cmds.about(batch=True):
    cmds.evalDeferred(_init_, lowestPriority=True)
