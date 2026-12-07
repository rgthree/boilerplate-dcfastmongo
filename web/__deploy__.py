import subprocess
import sys
import os
import getpass

IMAGE_NAME = "%%project_name%%-web"
IMAGE_TAG = "latest"
DOCKERFILE_DIR = "."
BUILD_ARGS = "--build-arg ENVIRONMENT=prod"

TARGET_USER = "mytargetuser"
TARGET_HOST = "10.10.10.10"
TARGET_TMP_PATH = "/tmp"

def run_command(command, description):
  """Helper function to run a system command and handle errors."""
  print(f"\n[+] {description}...")
  try:
    # Using shell=True to easily support piping and gzip syntax
    result = subprocess.run(command, shell=True, check=True, text=True, capture_output=True)
    if result.stdout:
      print(result.stdout.strip())
    return True
  except subprocess.CalledProcessError as e:
    print(f"[-] Error during: {description}")
    print(f"[-] Command: {e.cmd}")
    print(f"[-] Exit Code: {e.returncode}")
    print(f"[-] Error Output:\n{e.stderr}")
    return False

def main():
  full_image_name = f"{IMAGE_NAME}:{IMAGE_TAG}"
  tar_filename = f"{IMAGE_NAME}.tar.gz"
  local_tar_path = os.path.join("/tmp", tar_filename)
  remote_tar_path = f"{TARGET_TMP_PATH}/{tar_filename}"

  print(f"=== Docker Image Transfer ===")
  print(f"Image:  {full_image_name}")
  print(f"Server: {TARGET_USER}@{TARGET_HOST}")

    # 1. Ask for the password securely upfront
  password = getpass.getpass(prompt=f"Enter SSH password for {TARGET_USER}@{TARGET_HOST}: ")
  if not password:
    print("[X] Password cannot be empty.")
    sys.exit(1)

  # Check if sshpass is installed locally
  if subprocess.run("which sshpass", shell=True, capture_output=True).returncode != 0:
    print("[X] 'sshpass' is required to automate password authentication.")
    print("Please install it first:")
    print("  macOS:  brew install sshpass")
    print("  Ubuntu/Debian: sudo apt-get install sshpass")
    print("  CentOS/RHEL:   sudo yum install sshpass")
    sys.exit(1)

  # Construct the sshpass base prefix
  # export SSHPASS keeps the password out of the process list (ps aux) for basic safety
  ssh_prefix = f"export SSHPASS='{password}' && sshpass -e"



  print("Building locally.")
  build_cmd = f"docker build {BUILD_ARGS} -t {full_image_name} {DOCKERFILE_DIR}"
  if not run_command(build_cmd, f"Building Docker image '{full_image_name}'"):
    sys.exit(1)
  print(" > Done.")

  print("Save and compressing")
  save_cmd = f"docker save {full_image_name} | gzip > {local_tar_path}"
  if not run_command(save_cmd, f"Saving and compressing image to {local_tar_path}"):
    sys.exit(1)
  print(" > Done.")

  # 3. Transfer the tarball to the remote server via SCP
  print("Transferring")
  scp_cmd = f"{ssh_prefix} scp -o StrictHostKeyChecking=no {local_tar_path} {TARGET_USER}@{TARGET_HOST}:{remote_tar_path}"
  if not run_command(scp_cmd, "Transferring archive to remote server"):
    # Clean up local file before exiting
    if os.path.exists(local_tar_path):
      os.remove(local_tar_path)
    sys.exit(1)
  print(" > Done.")

  # 4. Load the image into the remote server's Docker daemon
  print("Loading docker with SSH")
  load_cmd = f"{ssh_prefix} ssh -o StrictHostKeyChecking=no {TARGET_USER}@{TARGET_HOST} 'docker load -i {remote_tar_path}'"
  if not run_command(load_cmd, "Loading image into remote Docker daemon"):
    sys.exit(1)
  print(" > Done.")

  print("Restarting web docker")
  load_cmd = f"{ssh_prefix} ssh -o StrictHostKeyChecking=no {TARGET_USER}@{TARGET_HOST} 'cd ~/dockers && dc web reup -d'"
  if not run_command(load_cmd, "Loading image into remote Docker daemon"):
    sys.exit(1)
  print(" > Done.")

  # 5. Clean up temporary files
  print("Cleaning up temporary files...")
  if os.path.exists(local_tar_path):
    os.remove(local_tar_path)

  cleanup_remote_cmd = f"{ssh_prefix} ssh -o StrictHostKeyChecking=no {TARGET_USER}@{TARGET_HOST} 'rm {remote_tar_path}'"
  run_command(cleanup_remote_cmd, "Cleaning up remote archive file")

  print("[==] Process complete! Your Docker image is successfully loaded on the remote server. [==]")

if __name__ == "__main__":
  main()
