# 3–5 minute operational walkthrough

Target length: about 4 minutes. Record the screen with the API running and Postman or the REST Client open. Keep the terminal visible briefly for startup and health status. Before recording, install dependencies and start the server with `npm start`.

1. **0:00–0:30 — Project and setup.** Show the folder structure, `.env.example`, README instructions, and the server startup message. Mention that the SQLite file is automatically created and persists between restarts.
2. **0:30–1:05 — Data model and validation.** Briefly show `src/db.js` and `src/taskValidation.js`; point out UUIDs, timestamps, required trimmed title, 100-character limit, boolean completion, and optional date.
3. **1:05–2:20 — Create and read.** Send the valid POST request and show its 201 response and generated id. Run GET all, GET with `completed=true`, then GET one using the created id. Show the empty-title request returning 400.
4. **2:20–3:15 — Update and delete.** PATCH the completion flag and show 200 with the updated timestamp. Delete the task and show 204. GET it again to show the JSON 404 response.
5. **3:15–3:45 — Error handling and persistence.** Show malformed JSON returning 400, the `/health` response, and optionally restart the server and show that previously retained tasks remain in SQLite.
6. **3:45–4:00 — Close.** Show the project README and report/repository placeholders. Do not display `.env` values or credentials in the recording.

This file is a recording guide, not a recorded video. Capture and save the screen recording as `walkthrough.mp4` before submission.
