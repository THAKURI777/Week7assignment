const { randomUUID } = require('node:crypto');
const db = require('./db');

function toTask(row) {
  if (!row) return null;
  return {
    id: row.id,
    title: row.title,
    description: row.description,
    isCompleted: Boolean(row.isCompleted),
    dueDate: row.dueDate,
    createdAt: row.createdAt,
    updatedAt: row.updatedAt,
  };
}

const selectFields = 'id, title, description, isCompleted, dueDate, createdAt, updatedAt';

const Task = {
  all(completed) {
    const rows = completed === undefined
      ? db.prepare(`SELECT ${selectFields} FROM tasks ORDER BY createdAt DESC`).all()
      : db.prepare(`SELECT ${selectFields} FROM tasks WHERE isCompleted = ? ORDER BY createdAt DESC`).all(completed ? 1 : 0);
    return rows.map(toTask);
  },
  find(id) {
    return toTask(db.prepare(`SELECT ${selectFields} FROM tasks WHERE id = ?`).get(id));
  },
  create(fields) {
    const now = new Date().toISOString();
    const task = { id: randomUUID(), ...fields, isCompleted: fields.isCompleted ?? false, createdAt: now, updatedAt: now };
    db.prepare('INSERT INTO tasks (id, title, description, isCompleted, dueDate, createdAt, updatedAt) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .run(task.id, task.title, task.description ?? null, Number(task.isCompleted), task.dueDate ?? null, now, now);
    return this.find(task.id);
  },
  update(id, fields) {
    const current = this.find(id);
    if (!current) return null;
    const next = { ...current, ...fields, updatedAt: new Date().toISOString() };
    db.prepare('UPDATE tasks SET title = ?, description = ?, isCompleted = ?, dueDate = ?, updatedAt = ? WHERE id = ?')
      .run(next.title, next.description ?? null, Number(next.isCompleted), next.dueDate ?? null, next.updatedAt, id);
    return this.find(id);
  },
  delete(id) {
    return db.prepare('DELETE FROM tasks WHERE id = ?').run(id).changes > 0;
  },
};

module.exports = Task;
