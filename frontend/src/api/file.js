import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 60000,
});

// Response interceptor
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

/**
 * Upload file with progress callback
 * @param {File} file - File to upload
 * @param {Function} onProgress - Progress callback (0-100)
 * @param {string} taskCode - Optional task code
 * @returns {Promise}
 */
export function uploadFile(file, onProgress, taskCode = null) {
  const formData = new FormData();
  formData.append("file", file);
  if (taskCode) {
    formData.append("task_code", taskCode);
  }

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

/**
 * Get file list
 * @param {Object} params - Query params
 * @param {number} params.page - Page number
 * @param {number} params.page_size - Items per page
 * @returns {Promise}
 */
export function getFileList(params = {}) {
  return api.get("/files/", { params });
}

/**
 * Delete file by ID
 * @param {number} fileId - File ID
 * @returns {Promise}
 */
export function deleteFile(fileId) {
  return api.delete(`/files/${fileId}/`);
}

export function getTaskList(params = {}) {
  return api.get("/tasks/", { params });
}

export function createTask(data) {
  return api.post("/tasks/", data);
}

export function getTaskDetail(taskId) {
  return api.get(`/tasks/${taskId}/`);
}

export function updateTask(taskId, data) {
  return api.put(`/tasks/${taskId}/`, data);
}

export function deleteTask(taskId) {
  return api.delete(`/tasks/${taskId}/`);
}

export function getTaskByCode(taskCode) {
  return api.get(`/tasks/code/${taskCode}/`);
}

export function getTaskFiles(taskId, params = {}) {
  return api.get(`/tasks/${taskId}/files/`, { params });
}

export function closeTask(taskId) {
  return api.post(`/tasks/${taskId}/close/`);
}

export function reopenTask(taskId) {
  return api.post(`/tasks/${taskId}/reopen/`);
}
