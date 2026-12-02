# SQLite exercise

The API and DB Browser can inspect the same local `tasks.db`. The SQL examples below were executed against a disposable database containing the three seed tasks and two tasks created through the API.

```sql
SELECT * FROM tasks;
SELECT * FROM tasks WHERE done = 1;
SELECT COUNT(*) FROM tasks;
UPDATE tasks SET done = 1;
DELETE FROM tasks WHERE done = 1;
```

Before any direct changes, the count query returned five rows and the completed query returned the one completed seed task. After the update, `GET /tasks` immediately showed all five tasks as completed. After the delete, the same endpoint returned `[]`. A restart left the intentionally emptied table empty.

The screenshot shows the five tasks in DB Browser after the update and before the delete.
