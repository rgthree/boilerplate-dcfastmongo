# Initialization

1. Run the `python3 initialize.py` first to set up.

# Overview

This project contains the development source and build files. Development is done here with live
files, and the docker image can be built and deployed elsewhere as a standalone docker image.

The project is a nodejs instance running **fastify**, leveraging **handlebars** for templating
and connects to the **mongodb** database.

# Directory & File Structure:

- `/x.docker-compose.yaml`: The root docker compose that bundles the web image itself and any other
  services (database, admin panel, db-gate for raw db gui access, etc.)
- `/db`: The filesystem volume for the database.
- `/web`: The root project directory with config and the Dockerfile itself.
- `/web/src`: The source directory containing the raw TypeScript and static files.
- `/web/src/server`: The server directories, containing all TS and handlebar templates. This
  largely is transpiled directly to the distribution directory.
- `/web/src/shared`: Shared TS and resources, like types definition or utilities.
- `/web/src/static`: Static files. These are copied to `www` and served from the fastify/static
  plugin on root.
- `/web/src/client`: The client source code. This is transpiled and then uglified into a single
  script built into the static directory during building.

## Docker

The web/Dockerfile is setup to handle both dev (with fast reloading) and prod building.

<!-- Deploy with `pnpm run docker-deploy` which uses the `__deploy__.py` script. -->

## Packages and Scripts

The `web/package.json` handles the importing of the needed packages.

`pnpm` is used as the management system. If packages are changed, `pnpm install` should be run to
install the dependencies and generate the `pnpm-lock.yaml` file. Afterwards, a clean docker rebuild
should be run to copy and instantiate the new packages in the docker image.

There are several scripts defined in the that can be run with `pnpm`.

- `pnpm run src-build`: builds the source. This is equivilant as running `python3 __build__.py`.
- `pnpm run docker-clean-build`: Builds the docker file and starts the server.
- `pnpm run docker-stop`: stops the running container.
- `pnpm run docker-start`: starts the container without a rebuid.
- `pnpm run docker-logs`: opens the container logs and follows them.

### Cleanup

docker volume ls --filter dangling=true

df --human-readable --total
docker image ls -f "dangling=true"
docker image prune -a -f
docker builder prune -a

docker system prune -af

# Useful extensions

- `es6-string-html` and `es6-string-css` Allow syntax highlighting for css and html markup in strings (in the client components).

<!- - http://textfiles.com/underconstruction/ - - >
[gifcities](https://gifcities.org/)

<!-- ----------

# Admin

## Setup

### Docker

lighttpd was chosen b/c it is both lightweight and can execute python simply as cgi.

### Configuration

#### Docker

The DockerFile is at `lighttpd/docker/DockerFile` and install python and the necessary packages
on an alpine base.

### #Server Config

The main config is at `lighttpd/conf/lighttpd.conf` and sets up the server.

Specifically, it maps anything as `.../api/action` to the htdocs' `.../api/action.py`

The python cgi config is at `lighttpd/conf/conf-enabled/10-cgi.conf`

 -->
