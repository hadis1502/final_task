import http.server
import json
import os
from http import HTTPStatus

# Файл для хранения задач
TASKS_FILE = 'tasks.txt'
SERVER_PORT = 8000

# Загрузка задач из файла
def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

# Сохранение задач в файл
def save_tasks(tasks):
    with open(TASKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

# Глобальный список задач
tasks = load_tasks()

# Генерация уникального ID
def generate_id():
    return max((task['id'] for task in tasks), default=0) + 1

# Обработка HTTP-запросов
class TaskHandler(http.server.BaseHTTPRequestHandler):

    def do_POST(self):
        # Разбор пути
        path_parts = self.path.strip('/').split('/')
        
        if self.path == '/tasks':
            # Создание задачи
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode('utf-8'))
            except json.JSONDecodeError:
                self.send_error(HTTPStatus.BAD_REQUEST, 'Invalid JSON')
                return

            if 'title' not in data or 'priority' not in data:
                self.send_error(HTTPStatus.BAD_REQUEST, 'Missing title or priority')
                return

            task = {
                'id': generate_id(),
                'title': data['title'],
                'priority': data['priority'],
                'isDone': False
            }
            tasks.append(task)
            save_tasks(tasks)

            self.send_response(HTTPStatus.CREATED)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(task, ensure_ascii=False).encode('utf-8'))

        elif len(path_parts) == 3 and path_parts[0] == 'tasks' and path_parts[2] == 'complete':
            # Отметка о выполнении
            try:
                task_id = int(path_parts[1])
            except ValueError:
                self.send_error(HTTPStatus.BAD_REQUEST, 'Invalid ID')
                return

            task = next((t for t in tasks if t['id'] == task_id), None)
            if task is None:
                self.send_error(HTTPStatus.NOT_FOUND, 'Task not found')
                return

            task['isDone'] = True
            save_tasks(tasks)

            self.send_response(HTTPStatus.OK)
            self.end_headers()

        else:
            self.send_error(HTTPStatus.NOT_FOUND, 'Not found')

    def do_GET(self):
        if self.path == '/tasks':
            # Получение списка задач
            self.send_response(HTTPStatus.OK)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(tasks, ensure_ascii=False).encode('utf-8'))
        else:
            self.send_error(HTTPStatus.NOT_FOUND, 'Not found')


# Запуск сервера
if __name__ == '__main__':
    server = http.server.HTTPServer(('localhost', SERVER_PORT), TaskHandler)
    print(f'Server running on http://localhost:{SERVER_PORT}')
    server.serve_forever()
