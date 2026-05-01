from js import document, window
from datetime import datetime, date
import json

class TodoApp:
    def __init__(self):
        self.tasks = []
        self.current_filter = "all"
        self.load_tasks_from_storage()
        self.bind_events()
        self.render_tasks()

    def load_tasks_from_storage(self):
        stored = window.localStorage.getItem("todo_tasks")
        if stored:
            self.tasks = json.loads(stored)
        else:
            self.tasks = []

    def save_tasks_to_storage(self):
        window.localStorage.setItem("todo_tasks", json.dumps(self.tasks))

    def bind_events(self):
        add_btn = document.getElementById("add-task-btn")
        add_btn.addEventListener("click", self.add_task)

        task_input = document.getElementById("task-input")
        task_input.addEventListener("keypress", self.on_task_input_keypress)

        document.getElementById("filter-all").addEventListener("click", lambda e: self.set_filter("all"))
        document.getElementById("filter-active").addEventListener("click", lambda e: self.set_filter("active"))
        document.getElementById("filter-completed").addEventListener("click", lambda e: self.set_filter("completed"))

        document.getElementById("import-btn").addEventListener("click", self.trigger_import)
        document.getElementById("export-btn").addEventListener("click", self.export_data)
        document.getElementById("file-input").addEventListener("change", self.handle_file_import)

    def on_task_input_keypress(self, event):
        if event.key == "Enter":
            self.add_task(event)

    def add_task(self, event):
        task_input = document.getElementById("task-input")
        deadline_input = document.getElementById("deadline-input")
        
        task_text = task_input.value.strip()
        deadline = deadline_input.value
        
        if not task_text:
            return
        
        today = date.today().isoformat()
        new_task = {
            "id": self.generate_id(),
            "text": task_text,
            "completed": False,
            "deadline": deadline if deadline else None,
            "created_at": today
        }
        
        self.tasks.append(new_task)
        self.save_tasks_to_storage()
        self.render_tasks()
        
        task_input.value = ""
        deadline_input.value = ""

    def generate_id(self):
        import time
        return str(int(time.time() * 1000))

    def toggle_task(self, task_id):
        for task in self.tasks:
            if task["id"] == task_id:
                task["completed"] = not task["completed"]
                break
        self.save_tasks_to_storage()
        self.render_tasks()

    def delete_task(self, task_id):
        self.tasks = [task for task in self.tasks if task["id"] != task_id]
        self.save_tasks_to_storage()
        self.render_tasks()

    def set_filter(self, filter_type):
        self.current_filter = filter_type
        self.update_filter_buttons()
        self.render_tasks()

    def update_filter_buttons(self):
        for btn_id, filter_val in [("filter-all", "all"), ("filter-active", "active"), ("filter-completed", "completed")]:
            btn = document.getElementById(btn_id)
            if self.current_filter == filter_val:
                btn.classList.add("active")
            else:
                btn.classList.remove("active")

    def get_filtered_tasks(self):
        if self.current_filter == "active":
            return [t for t in self.tasks if not t["completed"]]
        elif self.current_filter == "completed":
            return [t for t in self.tasks if t["completed"]]
        return self.tasks

    def is_overdue(self, deadline):
        if not deadline:
            return False
        today = date.today().isoformat()
        return deadline < today

    def render_tasks(self):
        task_list = document.getElementById("task-list")
        task_list.innerHTML = ""
        
        filtered_tasks = self.get_filtered_tasks()
        
        if not filtered_tasks:
            empty_msg = document.createElement("div")
            empty_msg.className = "empty-message"
            empty_msg.textContent = "暂无任务，添加一个新任务开始吧！"
            task_list.appendChild(empty_msg)
            return

        for task in filtered_tasks:
            task_element = self.create_task_element(task)
            task_list.appendChild(task_element)

    def create_task_element(self, task):
        task_div = document.createElement("div")
        task_div.className = f"task-item {'completed' if task['completed'] else ''}"
        
        overdue = self.is_overdue(task["deadline"]) and not task["completed"]
        if overdue:
            task_div.classList.add("overdue")

        checkbox_div = document.createElement("div")
        checkbox_div.className = "checkbox"
        checkbox = document.createElement("input")
        checkbox.type = "checkbox"
        checkbox.checked = task["completed"]
        checkbox.addEventListener("change", lambda e, tid=task["id"]: self.toggle_task(tid))
        checkbox_div.appendChild(checkbox)

        content_div = document.createElement("div")
        content_div.className = "task-content"

        text_span = document.createElement("span")
        text_span.className = "task-text"
        text_span.textContent = task["text"]

        meta_div = document.createElement("div")
        meta_div.className = "task-meta"

        if task["deadline"]:
            deadline_span = document.createElement("span")
            deadline_span.className = "deadline"
            deadline_span.textContent = f"截止: {task['deadline']}"
            meta_div.appendChild(deadline_span)

        created_span = document.createElement("span")
        created_span.className = "created-date"
        created_span.textContent = f"创建: {task['created_at']}"
        meta_div.appendChild(created_span)

        content_div.appendChild(text_span)
        content_div.appendChild(meta_div)

        delete_btn = document.createElement("button")
        delete_btn.className = "delete-btn"
        delete_btn.textContent = "删除"
        delete_btn.addEventListener("click", lambda e, tid=task["id"]: self.delete_task(tid))

        task_div.appendChild(checkbox_div)
        task_div.appendChild(content_div)
        task_div.appendChild(delete_btn)

        return task_div

    def trigger_import(self, event):
        file_input = document.getElementById("file-input")
        file_input.click()

    def handle_file_import(self, event):
        file_input = event.target
        if not file_input.files:
            return
        
        file = file_input.files[0]
        reader = window.FileReader.new()
        
        def on_load(e):
            try:
                content = reader.result
                imported_tasks = json.loads(content)
                
                if isinstance(imported_tasks, list):
                    self.tasks = imported_tasks
                    self.save_tasks_to_storage()
                    self.render_tasks()
                    window.alert(f"成功导入 {len(imported_tasks)} 个任务！")
                else:
                    window.alert("文件格式不正确，请导入正确的 JSON 文件。")
            except Exception as ex:
                window.alert(f"导入失败: {str(ex)}")
        
        reader.onload = on_load
        reader.readAsText(file)
        file_input.value = ""

    def export_data(self, event):
        if not self.tasks:
            window.alert("没有任务可导出！")
            return
        
        json_data = json.dumps(self.tasks, indent=2, ensure_ascii=False)
        blob = window.Blob.new([json_data], {"type": "application/json"})
        url = window.URL.createObjectURL(blob)
        
        a = document.createElement("a")
        a.href = url
        a.download = f"todo_list_{date.today().isoformat()}.json"
        a.click()
        
        window.URL.revokeObjectURL(url)


app = TodoApp()
