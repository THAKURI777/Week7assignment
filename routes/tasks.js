const express = require('express');
const Task = require('../taskModel');
const { validateTask } = require('../taskValidation');

const router = express.Router();

router.post('/', (req, res, next) => {
  try {
    const { errors, fields } = validateTask(req.body);
    if (errors.length) return res.status(400).json({ error: 'Validation failed', details: errors });
    return res.status(201).json(Task.create(fields));
  } catch (error) { return next(error); }
});

router.get('/', (req, res, next) => {
  try {
    let completed;
    if (req.query.completed !== undefined) {
      if (!['true', 'false'].includes(req.query.completed)) {
        return res.status(400).json({ error: 'Query parameter completed must be true or false.' });
      }
      completed = req.query.completed === 'true';
    }
    return res.status(200).json(Task.all(completed));
  } catch (error) { return next(error); }
});

router.get('/:id', (req, res, next) => {
  try {
    const task = Task.find(req.params.id);
    return task ? res.status(200).json(task) : res.status(404).json({ error: 'Task not found.' });
  } catch (error) { return next(error); }
});

function updateTask(req, res, next, requireTitle) {
  try {
    const { errors, fields } = validateTask(req.body, { partial: !requireTitle });
    if (errors.length) return res.status(400).json({ error: 'Validation failed', details: errors });
    const updates = requireTitle
      ? { description: null, isCompleted: false, dueDate: null, ...fields }
      : fields;
    const task = Task.update(req.params.id, updates);
    return task ? res.status(200).json(task) : res.status(404).json({ error: 'Task not found.' });
  } catch (error) { return next(error); }
}

router.put('/:id', (req, res, next) => updateTask(req, res, next, true));
router.patch('/:id', (req, res, next) => updateTask(req, res, next, false));

router.delete('/:id', (req, res, next) => {
  try {
    return Task.delete(req.params.id)
      ? res.status(204).end()
      : res.status(404).json({ error: 'Task not found.' });
  } catch (error) { return next(error); }
});

module.exports = router;
