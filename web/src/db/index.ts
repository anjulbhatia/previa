import Database from "better-sqlite3";
import { drizzle } from "drizzle-orm/better-sqlite3";
import path from "node:path";

import * as schema from "./schema";

const databasePath =
  process.env.PREVIA_DB_PATH ?? path.join(process.cwd(), "..", "data", "previa.sqlite");

const sqlite = new Database(databasePath, { readonly: true, fileMustExist: false });

export const db = drizzle(sqlite, { schema });
export { schema };
