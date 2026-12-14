const fs = require('node:fs');

const base = process.env.API_BASE_URL || 'http://127.0.0.1:3000';
async function request(path, method = 'GET', body) {
  const response = await fetch(`${base}${path}`, {
    method,
    headers: body === undefined ? {} : { 'content-type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await response.text();
  return { status: response.status, data: text ? JSON.parse(text) : null };
}

(async () => {
  const health = await request('/health');
  const create = await request('/api/tasks', 'POST', {
    title: 'API verification task',
    description: 'Temporary task used to verify the live endpoints',
    dueDate: '2027-01-15T10:00:00.000Z',
  });
  const id = create.data.id;
  const list = await request('/api/tasks');
  const filtered = await request('/api/tasks?completed=false');
  const one = await request(`/api/tasks/${id}`);
  const patch = await request(`/api/tasks/${id}`, 'PATCH', { isCompleted: true });
  const put = await request(`/api/tasks/${id}`, 'PUT', { title: 'Replacement task title' });
  const invalid = await request('/api/tasks', 'POST', { title: '   ' });
  const missing = await request('/api/tasks/00000000-0000-4000-8000-000000000000');
  const deleted = await request(`/api/tasks/${id}`, 'DELETE');
  const afterDelete = await request(`/api/tasks/${id}`);
  const malformedResponse = await fetch(`${base}/api/tasks`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: '{bad json',
  });
  const results = {
    health: health.status,
    create: create.status,
    list: list.status,
    filter: filtered.status,
    readOne: one.status,
    patch: patch.status,
    patchUpdatedCompletion: patch.data.isCompleted,
    put: put.status,
    putResetsOmittedFields: put.data.description === null && put.data.isCompleted === false && put.data.dueDate === null,
    invalidTitle: invalid.status,
    missingTask: missing.status,
    delete: deleted.status,
    deletedTask: afterDelete.status,
    malformedJson: malformedResponse.status,
  };
  const expected = { health: 200, create: 201, list: 200, filter: 200, readOne: 200, patch: 200, patchUpdatedCompletion: true, put: 200, putResetsOmittedFields: true, invalidTitle: 400, missingTask: 404, delete: 204, deletedTask: 404, malformedJson: 400 };
  for (const [key, value] of Object.entries(expected)) {
    if (results[key] !== value) throw new Error(`${key}: expected ${value}, received ${results[key]}`);
  }
  fs.mkdirSync('evidence', { recursive: true });
  fs.writeFileSync('evidence/api-run.json', `${JSON.stringify({ task: create.data, results }, null, 2)}\n`);
  console.log(JSON.stringify(results, null, 2));
  console.log('All live endpoint checks passed.');
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
