const allowed = new Set(['title', 'description', 'isCompleted', 'dueDate']);

function validateTask(body, { partial = false } = {}) {
  const errors = [];
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return { errors: ['Request body must be a JSON object.'] };
  }

  for (const key of Object.keys(body)) {
    if (!allowed.has(key)) errors.push(`Unknown field: ${key}.`);
  }
  if (!partial && !Object.hasOwn(body, 'title')) errors.push('Title is required.');
  if (partial && Object.keys(body).length === 0) errors.push('Provide at least one field to update.');

  const fields = {};
  if (Object.hasOwn(body, 'title')) {
    if (typeof body.title !== 'string') errors.push('Title must be a string.');
    else {
      const title = body.title.trim();
      if (!title) errors.push('Title is required.');
      else if (title.length > 100) errors.push('Title must be 100 characters or fewer.');
      else fields.title = title;
    }
  }
  if (Object.hasOwn(body, 'description')) {
    if (body.description !== null && typeof body.description !== 'string') errors.push('Description must be a string or null.');
    else fields.description = body.description;
  }
  if (Object.hasOwn(body, 'isCompleted')) {
    if (typeof body.isCompleted !== 'boolean') errors.push('isCompleted must be a boolean.');
    else fields.isCompleted = body.isCompleted;
  }
  if (Object.hasOwn(body, 'dueDate')) {
    if (body.dueDate !== null && (typeof body.dueDate !== 'string' || Number.isNaN(Date.parse(body.dueDate)))) {
      errors.push('dueDate must be a valid date-time string or null.');
    } else fields.dueDate = body.dueDate === null ? null : new Date(body.dueDate).toISOString();
  }
  return { errors, fields };
}

module.exports = { validateTask };
