import Database from "better-sqlite3";
import path from "path";

const dbPath = path.join(process.cwd(), "hospital_manager.db");
const db = new Database(dbPath);

export default db;