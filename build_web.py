import os
import shutil

os.system("cd web && npm run build")
if os.path.isdir("brainlib/webserver/static"):
    shutil.rmtree("brainlib/webserver/static")
shutil.copytree("web/dist", "brainlib/webserver/static")
