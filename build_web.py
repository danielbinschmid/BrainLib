import os
import shutil

os.system("cd web && npm run build")
shutil.rmtree("brainlib/webserver/static")
shutil.copytree("web/dist", "brainlib/webserver/static")
