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

export function uploadFile(file, onProgress, taskCode = null) {
  const formData = new FormData();
  formData.append("file", file);
  if (taskCode) formData.append("task_code", taskCode);

  return api.post("/files/upload/", formData, {
    headers: { "Content-Type": "multipart/form-data" },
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

export function getFileList(params = {}) {
  return api.get("/files/", { params });
}

export function deleteFile(fileId) {
  return api.delete(`/files/${fileId}/`);
}
