import type {ObjectId} from 'mongodb';

export interface Item {
  _id?: ObjectId;
  slug: string;
  title: string;
  url?: string;
  tags: string[];
}
