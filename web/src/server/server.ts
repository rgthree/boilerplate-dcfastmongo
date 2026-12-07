import Fastify, {FastifyRequest, FastifyReply} from "fastify";
import fastifyView from "@fastify/view";
import fastifyStatic from "@fastify/static";
import fastifyMongo from "@fastify/mongodb";
import handlebars from "handlebars";
import path from "path";
import {readdirSync} from "fs";

import MarkdownIt from "markdown-it";
import {spoiler} from "@mdit/plugin-spoiler";

import {fileURLToPath} from "url";

import {MONGO_URL, getAllItems} from "./db.js";
import {CACHE_BUST} from "./constants.js";

// html: false so user-written notes can't inject markup or scripts.
const MD = new MarkdownIt({html: false, linkify: true}).use(spoiler);

const FILENAME = fileURLToPath(import.meta.url);
const DIRNAME = path.dirname(FILENAME);

// Escapes `<` so data containing `</script>` can't break out of an inline <script> block.
handlebars.registerHelper("json", function (context: unknown) {
  return JSON.stringify(context ?? null).replace(/</g, "\\u003c");
});

function relPath(first: string, ...args: string[]) {
  if (args.length == 0 && first.includes("/")) {
    args = first.split("/");
    first = args.shift()!;
  }
  return path.join(DIRNAME, first, ...args);
}

const fastify = Fastify({
  logger: true,
  routerOptions: {
    ignoreTrailingSlash: true,
  },
});

fastify.register(fastifyStatic, {root: relPath("../static"), decorateReply: false});
fastify.register(fastifyMongo, {forceClose: true, url: MONGO_URL});
fastify.register(fastifyView, {
  engine: {handlebars: handlebars},
  root: relPath("views"),
  options: {
    partials: readdirSync(relPath("views"))
      .filter((f) => f.startsWith("_") && f.endsWith(".hbs"))
      .reduce(
        (acc, val) => {
          acc[path.basename(val, ".hbs")] = val;
          return acc;
        },
        {} as {[name: string]: string},
      ),
  },
});

fastify.get("/", async (request, reply) => {
  return reply.redirect("/items/", 302);
});

// With ignoreTrailingSlash, `/items/` also matches `/items`; doItemsReply redirects to the slash.
fastify.get("/items/", doItemsReply);
fastify.get(`/items/:slug`, doItemsReply);
async function doItemsReply(request: FastifyRequest, reply: FastifyReply) {
  const {slug} = request.params as {slug?: string};
  // Always ensure there's a slash at the end of the path, so relative links work correctly.
  if (!slug && !request.url.split("?")[0]?.endsWith("/")) {
    return reply.redirect("/items/", 301);
  }
  const items = await getAllItems(fastify);
  return reply.view("items", {
    cacheBust: CACHE_BUST,
    meta: {title: "Hello World"},
    items,
  });
}

fastify.listen(
  {
    port: Number(process.env["LISTEN_PORT"] ?? "8080"),
    host: "0.0.0.0",
  },
  (err, address) => {
    if (err) {
      console.error(err);
      process.exit(1);
    }
    console.log(`Server listening at ${address}`);
  },
);
