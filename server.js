require('dotenv').config();
const app = require('./src/app');
const db = require('./src/db');

const port = Number(process.env.PORT || 3000);
const server = app.listen(port, () => console.log(`To-Do API listening on http://localhost:${port}`));

function shutdown(signal) {
  console.log(`${signal} received; shutting down cleanly.`);
  server.close(() => {
    db.close();
    process.exit(0);
  });
}
process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));
