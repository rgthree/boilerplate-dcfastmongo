import type {FastifyInstance} from 'fastify';
import type {Collection} from 'mongodb';
import type {Item} from '../shared/types.js';

/** Reads a required env var, failing at startup rather than connecting with "undefined". */
function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

const MONGO_SERVER = requireEnv('MONGO_SERVER');
const MONGO_PORT = process.env['MONGO_PORT'] || '27017';
const MONGO_DB = requireEnv('MONGO_DB');
const MONGO_USER = encodeURIComponent(requireEnv('MONGO_USERNAME'));
const MONGO_PW = encodeURIComponent(requireEnv('MONGO_PASSWORD'));

export const MONGO_URL = `mongodb://${MONGO_USER}:${MONGO_PW}@${MONGO_SERVER}:${MONGO_PORT}/${MONGO_DB}?authSource=admin`;

export function getCollection<T extends {}>(fastify: FastifyInstance, table: string): Collection<T> {
  return fastify.mongo.db!.collection(table);
}

export function getItemsCollection(fastify: FastifyInstance): Collection<Item> {
  return getCollection(fastify, 'items');
}

export async function getAllItems(fastify: FastifyInstance): Promise<Item[]> {
  return getItemsCollection(fastify).find().toArray();
}

export async function getItem(fastify: FastifyInstance, slug: string): Promise<Item | null> {
  return getItemsCollection(fastify).findOne({slug});
}

export async function getAllItemsForTag(fastify: FastifyInstance, tag: string): Promise<Item[]> {
  return getItemsCollection(fastify).find({tags: tag}).toArray();
}
