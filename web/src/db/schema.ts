import { integer, sqliteTable, text } from "drizzle-orm/sqlite-core";

/**
 * Drizzle ORM schema for the operational SQLite store.
 *
 * This mirrors `core/db.py`. The analytics/ML tables live in CSV under
 * `data/v1`; this store only holds users, cases and notes.
 */

export const users = sqliteTable("users", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  name: text("name").notNull(),
  email: text("email").notNull().unique(),
  role: text("role", { enum: ["admin", "practitioner", "viewer"] })
    .notNull()
    .default("viewer"),
  createdAt: text("created_at").notNull(),
});

export const cases = sqliteTable("cases", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  personId: text("person_id").notNull(),
  title: text("title").notNull(),
  status: text("status", {
    enum: ["open", "in_review", "scheduled", "closed"],
  })
    .notNull()
    .default("open"),
  priority: text("priority", { enum: ["low", "moderate", "high"] })
    .notNull()
    .default("moderate"),
  pathway: text("pathway"),
  ownerId: integer("owner_id").references(() => users.id),
  summary: text("summary"),
  createdAt: text("created_at").notNull(),
  updatedAt: text("updated_at").notNull(),
});

export const caseNotes = sqliteTable("case_notes", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  caseId: integer("case_id")
    .notNull()
    .references(() => cases.id, { onDelete: "cascade" }),
  author: text("author").notNull(),
  body: text("body").notNull(),
  createdAt: text("created_at").notNull(),
});

export type UserRow = typeof users.$inferSelect;
export type CaseRow = typeof cases.$inferSelect;
export type CaseNoteRow = typeof caseNotes.$inferSelect;
