import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 60000,
});

api.interceptors.response.use(
  (response) => {
    const { data } = response;
    if (data.code === 200) return data;
    return Promise.reject(new Error(data.message || "请求失败"));
  },
  (error) => {
    const message =
      error.response?.data?.message || error.message || "网络错误";
    return Promise.reject(new Error(message));
  },
);

export function getTaskList(params = {}) {
  return api.get("/tasks/", { params });
}

export function getTaskDetail(taskId) {
  return api.get(`/tasks/${taskId}/`);
}

export function createTask(data) {
  return api.post("/tasks/", data);
}

export function updateTask(taskId, data) {
  return api.put(`/tasks/${taskId}/`, data);
}

export function deleteTask(taskId) {
  return api.delete(`/tasks/${taskId}/`);
}

export function toggleTaskStatus(taskId) {
  return api.post(`/tasks/${taskId}/toggle/`);
}

export function getTaskByCode(taskCode) {
  return api.get(`/tasks/code/${taskCode}/`);
}

export function getTaskFiles(taskId, params = {}) {
  return api.get("/files/", { params: { ...params, task_id: taskId } });
}

export function deleteFile(fileId) {
  return api.delete(`/files/${fileId}/`);
}
