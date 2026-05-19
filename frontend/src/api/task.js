import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 60000,
});

api.interceptors.response.use(
  (response) => {
    const { data } = response;
    if (data.code === 200) {
      return data;
    }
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

export function createTask(data) {
  return api.post("/tasks/", data);
}

export function getTaskDetail(taskId) {
  return api.get(`/tasks/${taskId}/`);
}

export function deleteTask(taskId) {
  return api.delete(`/tasks/${taskId}/`);
}

export function toggleTaskStatus(taskId) {
  return api.post(`/tasks/${taskId}/toggle/`);
}

export function getTaskFiles(taskId, params = {}) {
  return api.get(`/tasks/${taskId}/files/`, { params });
}

export function getTaskByCode(code) {
  return api.get(`/tasks/code/${code}/`);
}

export function uploadFileToTask(file, taskCode, onProgress) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("task_code", taskCode);

  return api.post("/files/upload/", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
    onUploadProgress: (progressEvent) => {
      if (progressEvent.total) {
        const percent = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total,
        );
        onProgress?.(percent);
      }
    },
  });
}
