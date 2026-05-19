<template>
  <div class="task-detail-page" v-loading="loading">
    <div v-if="task" class="task-info-card">
      <div class="card-header">
        <div class="header-left">
          <button class="back-btn" @click="router.push('/tasks')">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
          <div>
            <h1 class="task-title">{{ task.title }}</h1>
            <p class="task-desc" v-if="task.description">{{ task.description }}</p>
          </div>
        </div>
        <span class="status-tag" :class="getStatusClass(task)">{{ getStatusLabel(task) }}</span>
      </div>

      <div class="info-grid">
        <div class="info-cell">
          <span class="info-label">截止时间</span>
          <span class="info-value">{{ task.deadline_str }}</span>
        </div>
        <div class="info-cell">
          <span class="info-label">允许类型</span>
          <span class="info-value">{{ formatTypes(task.allowed_types) }}</span>
        </div>
        <div class="info-cell">
          <span class="info-label">单文件限制</span>
          <span class="info-value">{{ formatSize(task.max_file_size) }}</span>
        </div>
        <div class="info-cell">
          <span class="info-label">收集进度</span>
          <span class="info-value">{{ task.file_count }} / {{ task.max_file_count }}</span>
        </div>
        <div class="info-cell">
          <span class="info-label">短链接</span>
          <span class="info-value link-value">
            {{ task.task_code }}
            <button class="copy-btn" @click="copyLink">复制链接</button>
          </span>
        </div>
      </div>

      <div class="action-bar">
        <button class="action-btn" @click="handleToggle">
          {{ task.status === 'active' ? '关闭任务' : '重新开启' }}
        </button>
        <button class="action-btn danger" @click="confirmDelete">删除任务</button>
      </div>
    </div>

    <div class="files-section" v-if="task">
      <div class="section-header">
        <h2>已收集文件</h2>
        <button class="refresh-btn" :class="{ 'is-loading': loadingFiles }" @click="fetchFiles(currentPage)">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M1 4V10H7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M23 20V14H17" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10M23 14L18.36 18.36A9 9 0 0 1 3.51 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </button>
      </div>

      <div class="file-list" v-loading="loadingFiles">
        <TransitionGroup name="list">
          <div v-for="file in files" :key="file.id" class="file-item">
            <div class="file-icon">
              <component :is="getFileIcon(file.file_type)" />
            </div>
            <div class="file-info">
              <span class="file-name">{{ file.original_name }}</span>
              <div class="file-meta">
                <span>{{ formatFileSize(file.file_size) }}</span>
                <span class="meta-divider">·</span>
                <span>{{ formatTime(file.created_at) }}</span>
              </div>
            </div>
            <button class="delete-btn" @click="handleDelete(file)">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M3 6H5H21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M19 6V20C19 21 18 22 17 22H7C6 22 5 21 5 20V6" stroke="currentColor" stroke-width="2"/>
                <path d="M8 6V4C8 3 9 2 10 2H14C15 2 16 3 16 4V6" stroke="currentColor" stroke-width="2"/>
              </svg>
            </button>
          </div>
        </TransitionGroup>

        <div v-if="!loadingFiles && files.length === 0" class="empty-state">
          <p>该任务还没有文件上传</p>
        </div>
      </div>

      <div v-if="total > pageSize" class="pagination">
        <button class="page-btn" :disabled="currentPage === 1" @click="fetchFiles(currentPage - 1)">
          <svg viewBox="0 0 24 24" fill="none"><path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
        </button>
        <span class="page-info">{{ currentPage }} / {{ totalPages }}</span>
        <button class="page-btn" :disabled="currentPage === totalPages" @click="fetchFiles(currentPage + 1)">
          <svg viewBox="0 0 24 24" fill="none"><path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
        </button>
      </div>
    </div>

    <div v-if="!task && !loading" class="not-found">
      <h2>任务不存在</h2>
      <button @click="router.push('/tasks')">返回任务列表</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, markRaw } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { Document, Picture, VideoPlay, Headset, FolderOpened } from "@element-plus/icons-vue";
import { getTaskDetail, getTaskFiles, toggleTaskStatus, deleteTask as deleteTaskApi } from "@/api/task";
import { deleteFile as deleteFileApi } from "@/api/file";

const route = useRoute();
const router = useRouter();
const task = ref(null);
const files = ref([]);
const total = ref(0);
const loading = ref(true);
const loadingFiles = ref(false);
const currentPage = ref(1);
const pageSize = ref(10);
const totalPages = computed(() => Math.ceil(total.value / pageSize.value));

function getStatusClass(taskData) {
  if (taskData.status === "closed") return "status-closed";
  if (taskData.is_expired) return "status-expired";
  if (taskData.file_count >= taskData.max_file_count) return "status-full";
  return "status-active";
}

function getStatusLabel(taskData) {
  if (taskData.status === "closed") return "已关闭";
  if (taskData.is_expired) return "已截止";
  if (taskData.file_count >= taskData.max_file_count) return "已满";
  return "进行中";
}

function formatTypes(types) {
  const labels = { image: "图片", document: "文档", video: "视频", audio: "音频", archive: "压缩包", all: "全部" };
  return types.split(",").map(t => labels[t.trim()] || t).join("、");
}

function formatSize(bytes) {
  if (bytes >= 1024 * 1024) return `${Math.round(bytes / 1024 / 1024)} MB`;
  return `${Math.round(bytes / 1024)} KB`;
}

function formatFileSize(bytes) {
  if (bytes === 0) return "0 B";
  const k = 1024;
  const sizes = ["B", "KB", "MB", "GB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
}

function formatTime(dateStr) {
  const date = new Date(dateStr);
  const now = new Date();
  const diff = now - date;
  if (diff < 60000) return "刚刚";
  if (diff < 3600000) return Math.floor(diff / 60000) + " 分钟前";
  if (diff < 86400000) return Math.floor(diff / 3600000) + " 小时前";
  return `${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

function getFileIcon(mimeType) {
  if (!mimeType) return markRaw(Document);
  if (mimeType.startsWith("image/")) return markRaw(Picture);
  if (mimeType.startsWith("video/")) return markRaw(VideoPlay);
  if (mimeType.startsWith("audio/")) return markRaw(Headset);
  if (mimeType.includes("zip") || mimeType.includes("rar")) return markRaw(FolderOpened);
  return markRaw(Document);
}

function fetchTask() {
  const id = route.params.id;
  loading.value = true;
  getTaskDetail(id)
    .then((res) => { task.value = res.data; })
    .catch((err) => ElMessage.error(err.message || "加载失败"))
    .finally(() => (loading.value = false));
}

function fetchFiles(page = 1) {
  loadingFiles.value = true;
  getTaskFiles(route.params.id, { page, page_size: pageSize.value })
    .then((res) => {
      files.value = res.data.items;
      total.value = res.data.total;
      currentPage.value = page;
    })
    .catch((err) => ElMessage.error(err.message || "加载失败"))
    .finally(() => (loadingFiles.value = false));
}

function copyLink() {
  const url = `${window.location.origin}/c/${task.value.task_code}`;
  navigator.clipboard.writeText(url).then(() => {
    ElMessage.success("链接已复制");
  }).catch(() => {
    const ta = document.createElement("textarea");
    ta.value = url;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
    ElMessage.success("链接已复制");
  });
}

async function handleToggle() {
  try {
    await toggleTaskStatus(task.value.id);
    ElMessage.success("操作成功");
    fetchTask();
  } catch (err) {
    ElMessage.error(err.message || "操作失败");
  }
}

async function confirmDelete() {
  try {
    await ElMessageBox.confirm("确定要删除此任务吗？所有关联文件将被解除关联。", "确认删除", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "warning",
    });
    await deleteTaskApi(task.value.id);
    ElMessage.success("删除成功");
    router.push("/tasks");
  } catch (err) {
    if (err !== "cancel") ElMessage.error(err.message || "删除失败");
  }
}

async function handleDelete(file) {
  try {
    await ElMessageBox.confirm(`确定删除 "${file.original_name}" 吗？`, "确认删除", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "warning",
    });
    await deleteFileApi(file.id);
    ElMessage.success("删除成功");
    fetchFiles(currentPage.value);
    if (task.value) task.value.file_count = Math.max(0, task.value.file_count - 1);
  } catch (err) {
    if (err !== "cancel") ElMessage.error(err.message || "删除失败");
  }
}

onMounted(() => {
  fetchTask();
  fetchFiles(1);
});
</script>

<style lang="scss" scoped>
.task-detail-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.task-info-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-xl);
  padding: var(--space-6);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  gap: var(--space-5);
}

.card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-4);
}

.header-left {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  flex: 1;
  min-width: 0;
}

.back-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg { width: 18px; height: 18px; color: var(--text-secondary); }
  &:hover svg { color: var(--primary-color); }
}

.task-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 var(--space-2);
}

.task-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
}

.status-tag {
  flex-shrink: 0;
  padding: 5px 12px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 600;

  &.status-active { background: rgba(16, 185, 129, 0.1); color: var(--success-color); }
  &.status-closed { background: rgba(156, 163, 175, 0.15); color: var(--text-tertiary); }
  &.status-expired { background: rgba(239, 68, 68, 0.1); color: var(--danger-color); }
  &.status-full { background: rgba(245, 158, 11, 0.1); color: var(--warning-color); }
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-3);
}

.info-cell {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: var(--space-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
}

.info-label {
  font-size: 12px;
  color: var(--text-tertiary);
}

.info-value {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);

  &.link-value {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }
}

.copy-btn {
  padding: 3px 10px;
  background: rgba(37, 99, 235, 0.1);
  border: none;
  border-radius: var(--radius-sm);
  font-size: 11px;
  color: var(--primary-color);
  cursor: pointer;
  transition: background var(--transition-fast);

  &:hover { background: var(--primary-color); color: white; }
}

.action-bar {
  display: flex;
  gap: var(--space-3);
  padding-top: var(--space-4);
  border-top: 1px solid var(--border-light);
}

.action-btn {
  padding: var(--space-3) var(--space-5);
  background: var(--bg-secondary);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  cursor: pointer;
  transition: all var(--transition-fast);

  &:hover { background: var(--primary-color); border-color: var(--primary-color); color: white; }

  &.danger {
    &:hover { background: var(--danger-color); border-color: var(--danger-color); }
  }
}

.files-section {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-xl);
  padding: var(--space-5);
  box-shadow: var(--shadow-sm);
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-4);

  h2 {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }
}

.refresh-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;

  svg { width: 18px; height: 18px; color: var(--text-secondary); }
  &:hover svg { color: var(--primary-color); }
  &.is-loading svg { animation: spin 1s linear infinite; }
}

.file-list {
  display: flex;
  flex-direction: column;
  min-height: 100px;
}

.file-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--border-light);
  transition: background var(--transition-fast);

  &:last-child { border-bottom: none; }
  &:hover { background: var(--bg-secondary); }
}

.file-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.1), rgba(14, 165, 233, 0.1));
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  :deep(svg) { width: 20px; height: 20px; color: var(--primary-color); }
}

.file-info {
  flex: 1;
  min-width: 0;

  .file-name {
    display: block;
    font-size: 14px;
    font-weight: 500;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 2px;
  }

  .file-meta {
    font-size: 12px;
    color: var(--text-tertiary);
  }

  .meta-divider { color: var(--border-default); margin: 0 4px; }
}

.delete-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  flex-shrink: 0;

  svg { width: 16px; height: 16px; color: var(--text-tertiary); }
  &:hover { background: rgba(239, 68, 68, 0.1); svg { color: var(--danger-color); } }
}

.empty-state {
  padding: var(--space-8) var(--space-4);
  text-align: center;
  color: var(--text-tertiary);
  font-size: 14px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-2) 0;
}

.page-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);

  svg { width: 16px; height: 16px; color: var(--text-secondary); }
  &:hover:not(:disabled) { background: var(--primary-color); svg { color: white; } }
  &:disabled { opacity: 0.4; cursor: not-allowed; }
}

.page-info {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
}

.not-found {
  text-align: center;
  padding: var(--space-12);

  h2 {
    font-size: 18px;
    color: var(--text-primary);
    margin-bottom: var(--space-4);
  }

  button {
    padding: var(--space-3) var(--space-5);
    background: var(--primary-gradient);
    border: none;
    border-radius: var(--radius-md);
    color: white;
    font-size: 14px;
    cursor: pointer;
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
