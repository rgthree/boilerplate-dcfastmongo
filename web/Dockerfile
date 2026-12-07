# We use stages to build a multi-env DockerFile as we want to copy the files in prod mode to
# deliver the self-contained image to another server, but have live files and dev deps in dev mode.

# Since we're using stages, we need to declare this at the top, global level. Defaults to prod so
# a plain `docker build` works; compose passes `dev`.
ARG ENVIRONMENT=prod
FROM node:lts-slim AS base

# Installed via npm (not corepack) since newer Node releases no longer bundle corepack. Keep in sync
# with `packageManager` in package.json.
RUN npm install -g pnpm@12.26.0

# Create app directory, mark as workdir, and copy the package files.
RUN mkdir -p /usr/src/app
WORKDIR /usr/src/app

COPY --chown=node:node package.json pnpm-lock.yaml  ./
RUN pnpm install --prod --frozen-lockfile --config.minimum-release-age=0

# Stage: Dev Environment
# Use the docker compose
FROM base AS dev-env
RUN echo "ENVIRONMENT: dev"

# In dev, we use the live filesystem
RUN mkdir -p ./dist
RUN chown -R node:node ./dist
VOLUME /usr/src/app/dist

EXPOSE 8080
USER node
CMD [ "./node_modules/nodemon/bin/nodemon.js", "-e", "js,hbs", "--delay", "2", "dist/server/server.js" ]

# Stage: Prod Environment
# docker build --build-arg ENVIRONMENT=prod -t myapp:prod .
FROM base AS prod-env
RUN echo "ENVIRONMENT: prod"
# In prod, copy the dist directory over
COPY --chown=node:node ./dist ./dist

EXPOSE 8080
USER node
CMD [ "node", "dist/server/server.js" ]

# Stage: Final, from the ENVIRONMENT arg
ARG ENVIRONMENT
FROM ${ENVIRONMENT}-env AS final
