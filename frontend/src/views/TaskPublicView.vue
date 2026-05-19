<template>
  <div class="public-page">
    <div class="public-container">
      <div v-if="loading" class="loading-state">
        <div class="spinner"></div>
        <p>加载中...</p>
      </div>

      <div v-else-if="notFound" class="not-found">
        <h2>任务不存在</h2>
        <p>此收集任务可能已被删除或链接错误</p>
      </div>

      <div v-else class="public-content">
        <header class="public-header">
          <div class="header-badge">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span>FileFlow 收集</span>
          </div>
        </header>

        <div class="task-header">
          <h1 class="task-title">{{ task.title }}</h1>
          <p class="task-desc" v-if="task.description">{{ task.description }}</p>
        </div>

        <div class="task-badges">
          <span class="badge deadline" :class="{ expired: task.is_expired }">
            截止: {{ task.deadline_str }}
          </span>
          <span class="badge progress">
            {{ task.file_count }} / {{ task.max_file_count }} 已收集
          </span>
        </div>

        <div class="constraint-info">
          <div class="constraint-item">
            <svg viewBox="0 0 24 24" fill="none">
              <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2"/>
              <path d="M3 9H21" stroke="currentColor" stroke-width="2"/>
            </svg>
            <span>{{ formatTypes(task.allowed_types) }}</span>
          </div>
          <div class="constraint-item">
            <svg viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
              <path d="M12 6V12L16 14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <span>单文件最大 {{ formatSize(task.max_file_size) }}</span>
          </div>
        </div>

        <div class="upload-section" :class="{ disabled: !isActive }">
          <div v-if="!isActive" class="disabled-overlay">
            <div class="disabled-icon">
              <svg viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                <path d="M12 8V12M12 16H12.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </div>
            <h3 class="disabled-title">{{ disabledTitle }}</h3>
            <p class="disabled-desc">{{ disabledDesc }}</p>
          </div>

          <div class="upload-zone" :class="{ 'is-dragover': isDragover, 'has-file': selectedFile, 'is-uploading': uploading }"
            @dragover.prevent="isDragover = true"
            @dragleave.prevent="isDragover = false"
            @drop.prevent="handleDrop"
            @click="triggerFileInput">
            <input ref="fileInput" type="file" class="file-input" @change="handleFileSelect" :disabled="uploading || !isActive" />

            <div class="upload-icon-wrap">
              <div class="upload-icon-bg"></div>
              <svg class="upload-icon" viewBox="0 0 24 24" fill="none">
                <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M17 8L12 3L7 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M12 3V15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>

            <div class="upload-text">
              <h3 v-if="!selectedFile">拖放文件到这里</h3>
              <h3 v-else class="file-selected">已选择文件</h3>
              <p v-if="!selectedFile">或 <span class="link">点击浏览</span> 选择文件</p>
              <p class="hint">{{ formatTypes(task.allowed_types) }}，单文件不超过 {{ formatSize(task.max_file_size) }}</p>
            </div>
          </div>

          <Transition name="slide-up">
            <div v-if="selectedFile" class="file-preview">
              <div class="file-info-row">
                <div class="file-icon-box">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
                  </svg>
                </div>
                <div class="file-details">
                  <span class="file-name">{{ selectedFile.name }}</span>
                  <span class="file-meta">{{ formatFileSize(selectedFile.size) }}</span>
                </div>
                <button v-if="!uploading" class="remove-btn" @click.stop="clearFile">
                  <svg viewBox="0 0 24 24" fill="none"><path d="M18 6L6 18M6 6L18 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
                </button>
              </div>

              <div v-if="uploading" class="progress-section">
                <div class="progress-bar">
                  <div class="progress-fill" :style="{ width: uploadProgress + '%' }"></div>
                </div>
                <span class="progress-text">{{ uploadProgress }}%</span>
              </div>

              <button v-if="!uploading" class="upload-btn" @click.stop="startUpload">开始上传</button>
            </div>
          </Transition>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute } from "vue-router";
import { ElMessage } from "element-plus";
import { getTaskByCode } from "@/api/task";
import { uploadFile } from "@/api/file";

const route = useRoute();
const task = ref(null);
const loading = ref(true);
const notFound = ref(false);
const fileInput = ref(null);
const selectedFile = ref(null);
const uploading = ref(false);
const uploadProgress = ref(0);
const isDragover = ref(false);

const isActive = computed(() => {
  if (!task.value) return false;
  if (task.value.status === "closed") return false;
  if (task.value.is_expired) return false;
  if (task.value.file_count >= task.value.max_file_count) return false;
  return true;
});

const disabledTitle = computed(() => {
  if (!task.value) return "";
  if (task.value.status === "closed") return "该收集已结束";
  if (task.value.is_expired) return "该收集已截止";
  if (task.value.file_count >= task.value.max_file_count) return "该收集已满";
  return "";
});

const disabledDesc = computed(() => {
  if (!task.value) return "";
  if (task.value.status === "closed") return "任务创建者已关闭此收集";
  if (task.value.is_expired) return `截止时间为 ${task.value.deadline_str}`;
  if (task.value.file_count >= task.value.max_file_count) return "已达到最大收集文件数量";
  return "";
});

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

function triggerFileInput() {
  if (!uploading.value && isActive.value) fileInput.value?.click();
}

function handleFileSelect(e) {
  const file = e.target.files?.[0];
  if (file) validateAndSetFile(file);
}

function handleDrop(e) {
  isDragover.value = false;
  const file = e.dataTransfer?.files?.[0];
  if (file) validateAndSetFile(file);
}

function validateAndSetFile(file) {
  if (file.size > task.value.max_file_size) {
    ElMessage.error(`文件大小不能超过 ${formatSize(task.value.max_file_size)}`);
    return;
  }
  selectedFile.value = file;
  uploadProgress.value = 0;
}

function clearFile() {
  selectedFile.value = null;
  uploadProgress.value = 0;
  if (fileInput.value) fileInput.value.value = "";
}

async function startUpload() {
  if (!selectedFile.value) return;
  uploading.value = true;
  uploadProgress.value = 0;

  try {
    await uploadFile(selectedFile.value, (p) => (uploadProgress.value = p), task.value.task_code);
    uploadProgress.value = 100;
    await new Promise((r) => setTimeout(r, 500));
    ElMessage.success("上传成功！");
    clearFile();
    task.value.file_count += 1;
  } catch (err) {
    ElMessage.error(err.message || "上传失败，请重试");
  }

  uploading.value = false;
}

onMounted(() => {
  const code = route.params.code;
  loading.value = true;
  getTaskByCode(code)
    .then((res) => { task.value = res.data; })
    .catch(() => { notFound.value = true; })
    .finally(() => (loading.value = false));
});
</script>

<style lang="scss" scoped>
.public-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-4);
  background: linear-gradient(135deg, #f5f7fa 0%, #e4ecf7 100%);
}

.public-container {
  width: 100%;
  max-width: 600px;
}

.loading-state, .not-found {
  text-align: center;
  padding: var(--space-12);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-default);
  border-top-color: var(--primary-color);
  border-radius: 50%;
  margin: 0 auto var(--space-4);
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.not-found {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  padding: var(--space-10);
  box-shadow: var(--shadow-lg);

  h2 { font-size: 20px; color: var(--text-primary); margin-bottom: var(--space-2); }
  p { color: var(--text-secondary); }
}

.public-content {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.public-header {
  padding: var(--space-4) var(--space-6);
  border-bottom: 1px solid var(--border-light);
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.04), rgba(14, 165, 233, 0.04));
}

.header-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--primary-color);

  svg { width: 18px; height: 18px; }
}

.task-header {
  padding: var(--space-6) var(--space-6) var(--space-3);
  text-align: center;
}

.task-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
  line-height: 1.3;
}

.task-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
}

.task-badges {
  display: flex;
  justify-content: center;
  gap: var(--space-3);
  padding: 0 var(--space-6);
}

.badge {
  padding: 6px 14px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;

  &.deadline {
    background: rgba(37, 99, 235, 0.08);
    color: var(--primary-color);
  }

  &.deadline.expired {
    background: rgba(239, 68, 68, 0.08);
    color: var(--danger-color);
  }

  &.progress {
    background: rgba(16, 185, 129, 0.08);
    color: var(--success-color);
  }
}

.constraint-info {
  display: flex;
  justify-content: center;
  gap: var(--space-4);
  padding: var(--space-4) var(--space-6);
  font-size: 13px;
  color: var(--text-secondary);
}

.constraint-item {
  display: flex;
  align-items: center;
  gap: 6px;

  svg { width: 16px; height: 16px; color: var(--primary-color); }
}

.upload-section {
  padding: 0 var(--space-6) var(--space-6);
  position: relative;

  &.disabled .upload-zone { opacity: 0.4; pointer-events: none; }
}

.disabled-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  pointer-events: none;
  z-index: 5;
}

.disabled-icon {
  width: 56px;
  height: 56px;
  background: rgba(156, 163, 175, 0.1);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: var(--space-3);

  svg { width: 28px; height: 28px; color: var(--text-tertiary); }
}

.disabled-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-1);
}

.disabled-desc {
  font-size: 13px;
  color: var(--text-secondary);
}

.upload-zone {
  padding: var(--space-10) var(--space-4);
  border: 2px dashed var(--border-default);
  border-radius: var(--radius-lg);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-4);
  cursor: pointer;
  transition: all var(--transition-base);

  &:hover, &.is-dragover {
    border-color: var(--primary-color);
    background: rgba(37, 99, 235, 0.03);
  }

  &.has-file {
    border-color: var(--success-color);
    border-style: solid;
    background: rgba(16, 185, 129, 0.03);
  }
}

.file-input { display: none; }

.upload-icon-wrap {
  position: relative;
  width: 72px;
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.upload-icon-bg {
  position: absolute;
  inset: 0;
  background: var(--primary-gradient);
  border-radius: var(--radius-lg);
  opacity: 0.1;
}

.upload-icon {
  width: 36px;
  height: 36px;
  color: var(--primary-color);
  position: relative;
  z-index: 2;
}

.upload-text {
  text-align: center;

  h3 {
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);

    &.file-selected { color: var(--success-color); }
  }

  p { font-size: 14px; color: var(--text-secondary); margin-bottom: 4px; }

  .link { color: var(--primary-color); font-weight: 500; text-decoration: underline; }

  .hint {
    font-size: 12px;
    color: var(--text-tertiary);
  }
}

.file-preview {
  margin-top: var(--space-4);
  padding: var(--space-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.file-info-row {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.file-icon-box {
  width: 40px;
  height: 40px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg { width: 20px; height: 20px; color: var(--primary-color); }
}

.file-details {
  flex: 1;
  min-width: 0;

  .file-name {
    display: block;
    font-size: 14px;
    font-weight: 600;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .file-meta { font-size: 12px; color: var(--text-secondary); }
}

.remove-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-card);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg { width: 18px; height: 18px; color: var(--text-tertiary); }
  &:hover { svg { color: var(--danger-color); } }
}

.progress-section {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.progress-bar {
  flex: 1;
  height: 8px;
  background: var(--bg-card);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--primary-gradient);
  border-radius: var(--radius-full);
  transition: width 0.3s ease;
}

.progress-text {
  font-size: 13px;
  font-weight: 600;
  color: var(--primary-color);
  width: 40px;
  text-align: right;
}

.upload-btn {
  padding: var(--space-3) var(--space-6);
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  text-align: center;
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  transition: all var(--transition-fast);

  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5); }
}

.slide-up-enter-active, .slide-up-leave-active {
  transition: all var(--transition-base);
}

.slide-up-enter-from, .slide-up-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>
