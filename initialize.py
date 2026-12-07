import os
import argparse
import shutil
from datetime import datetime

parser = argparse.ArgumentParser()
# action="store_true" sets args.verbose to True if passed, False otherwise
parser.add_argument("name", help="The name of the program.")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
now = datetime.now()


def do_template_fill(rel_path: str, var: str, value: str):
  tpl_path = os.path.join(SCRIPT_DIR, rel_path)
  tpl_content = ''
  with open(tpl_path, "r", encoding="utf-8") as file:
    tpl_content = file.read()
  tpl_content = tpl_content.replace(f'%%{var}%%', value)
  with open(tpl_path, "w", encoding="utf-8") as file:
    file.write(tpl_content)


def main():
  args = parser.parse_args()
  print("Writing x.docker-compose.yaml")
  do_template_fill('x.docker-compose.yaml', 'project_name', args.name)
  print(" > Done.")
  print("Writing web/package.json")
  do_template_fill(os.path.join('web', 'package.json'), 'project_name', args.name)
  print(" > Done.")
  print("Writing web/__deploy__.py")
  do_template_fill(os.path.join('web', '__deploy__.py'), 'project_name', args.name)
  print(" > Done.")
  print("Renaming .gitignore")
  os.rename('_gitignore', '.gitignore')
  print(" > Done.")
  print("Removing dummy files")
  os.unlink(os.path.join('db', 'data', '__delete__'))
  os.unlink(os.path.join('db', 'dbgate-data', '__delete__'))
  print(" > Done.")
  if os.path.isdir('.git'):
    print("Removing boilerplate .git")
    shutil.rmtree('.git')
    print(" > Done.")

  print("All Done. You're next steps are:")
  print(f"  - Rename this containing directory to '{args.name}'")
  print("  - Open x.docker-compose.env and set MONGODB_USER and MONGODB_PASS")
  print("  - Edit name, version, description etc. in `web/package.json`.")
  print("  - Edit/update any dependency versions in `web/package.json`.")
  print("  - `cd web` and run `pnpm install`.")
  print("  - `cd web` and run `pnpm run docker-clean-build`")
  print("  - Open Browser to port :3005 for app.")
  print("  - Open Browser to port :3055 for dbgate to set up table and documents.")
  print("  - `cd web` and edit username and host for deploy target.")
  print("  - `cd web` and edit username and host for deploy target.")
  return


if __name__ == "__main__":
  main()
