import crypto from "crypto";
import db from "./db";

function hashPassword(password, saltBuffer) {
  return crypto
    .createHash("sha256")
    .update(Buffer.concat([saltBuffer, Buffer.from(password, "utf8")]))
    .digest();
}

export function verifyLogin(username, password) {
  const stmt = db.prepare(`
    SELECT id, username, salt, pw_hash, role
    FROM users
    WHERE username = ? COLLATE NOCASE
  `);

  const row = stmt.get(username);

  if (!row) return null;

  const saltBuffer = Buffer.isBuffer(row.salt)
    ? row.salt
    : Buffer.from(row.salt);
  const storedHash = Buffer.isBuffer(row.pw_hash)
    ? row.pw_hash
    : Buffer.from(row.pw_hash);

  const computedHash = hashPassword(password, saltBuffer);

  if (!computedHash.equals(storedHash)) return null;

  return {
    id: row.id,
    username: row.username,
    role: row.role,
  };
}