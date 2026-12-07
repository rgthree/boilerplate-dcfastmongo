import argparse
import os
import subprocess
import shutil
import time
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# The .bin launcher resolves to esbuild.cmd on Windows and the shell script elsewhere.
ESBUILD = shutil.which('esbuild', path=os.path.join(SCRIPT_DIR, 'node_modules', '.bin'))


def _path(rel_path: str, *args) -> str:
  """Gets the relative path from this script."""
  if len(args) == 0 and '/' in rel_path:
    args = rel_path.split('/')
    rel_path = args.pop(0)
  return os.path.join(SCRIPT_DIR, rel_path, *args)


def rm(path: str):
  if not os.path.exists(path):
    return
  try:
    if os.path.isfile(path) or os.path.islink(path):
      os.unlink(path)  # Delete files or symlinks
    elif os.path.isdir(path):
      shutil.rmtree(path)  # Delete subdirectories completely
  except Exception as e:
    print(f"Failed to delete {path}. Reason: {e}")


def build() -> bool:
  now = datetime.now()
  print('Building ')

  # Shouldn't exist unless something is wrong, remove if it does.
  rm(_path('_dist'))

  # We build to a temporary "_dist" directory first.
  # Copy all of static, and server/views
  shutil.copytree(_path('src/static'), _path('_dist/static'))
  shutil.copytree(_path('src/server/views'), _path('_dist/server/views'))

  # Now we build server files.
  _ = subprocess.run([ESBUILD, "./src/server/*", "--platform=node", "--format=esm", "--outdir=./_dist/server/"], check=True)

  # Next, we build and bundle the specific client js we want:
  _ = subprocess.run([ESBUILD, "./src/client/index.ts", "--bundle", "--outfile=./_dist/static/js/index.js"], check=True)

  # Go through the constants.js file and replace any of our home-made vars.
  constants_path = _path('_dist/server/constants.js')
  constants_content = ''
  with open(constants_path, "r") as file:
    constants_content = file.read()
  # constants_content = constants_content.replace(
  #   "%%CACHE_BUST%%",
  #   now.strftime("%Y%m%d%H%M%S")[::-1]
  # )
  # 3. Write the modified data back
  with open(constants_path, "w") as file:
    file.write(constants_content)

  # Next, we remove everything under `dist` _except_ the actual dist folder (so docker stays linked)
  # and then copy of the contents of `_dist` to `dist`
  if os.path.isdir(_path('dist')):
    for filename in os.listdir(_path('dist')):
      rm(os.path.join(_path('dist'), filename))
  shutil.copytree(_path('_dist'), _path('dist'), dirs_exist_ok=True)

  # And finally cleanup.
  rm(_path('_dist'))

  return True


def build_server() -> bool:
  print('Building Server')
  if os.path.exists(_path('dist/server')):
    shutil.rmtree(_path('dist/server'))
  shutil.copytree(_path('src/static'), _path('dist/static'))
  return True


if __name__ == "__main__":
  parser = argparse.ArgumentParser()
  parser.add_argument("-e", "--env", default='PROD', action="store_true")
  args = parser.parse_args()

  start = time.time()
  build()
  # build_server()
  print(f'Finished all in {round(time.time() - start, 3)}s')
