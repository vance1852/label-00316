<template>
  <div class="tasks-page">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">收集任务</h1>
        <p class="page-desc">创建收集任务，生成专属链接，让他人向你指定的格式和数量上传文件</p>
      </div>
      <button class="create-btn" @click="showCreateModal = true">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 5V19M5 12H19" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
        </svg>
        创建任务
      </button>
    </div>

    <div class="tasks-grid" v-loading="loading">
      <div v-for="task in tasks" :key="task.id" class="task-card" @click="goToDetail(task.id)">
        <div class="card-top">
          <h3 class="task-title">{{ task.title }}</h3>
          <span class="status-tag" :class="getStatusClass(task)">
            {{ getStatusLabel(task) }}
          </span>
        </div>
        <p class="task-desc" v-if="task.description">{{ task.description }}</p>
        <div class="task-info">
          <div class="info-item">
            <svg viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
              <path d="M12 6V12L16 14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <span>截止: {{ task.deadline_str }}</span>
          </div>
          <div class="info-item">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
            </svg>
            <span>{{ task.file_count }} / {{ task.max_file_count }}</span>
          </div>
        </div>
        <div class="card-actions" @click.stop>
          <button class="action-btn link-btn" @click="copyLink(task)">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M10 13A5 5 0 0 0 15 18H18A5 5 0 0 0 18 8H15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M14 11A5 5 0 0 0 9 6H6A5 5 0 0 0 6 16H9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
          <button class="action-btn" @click="handleToggle(task)">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M1 4V10H7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M23 20V14H17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10M23 14L18.36 18.36A9 9 0 0 1 3.51 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
          <button class="action-btn danger" @click="confirmDelete(task)">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M3 6H5H21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              <path d="M19 6V20C19 21 18 22 17 22H7C6 22 5 21 5 20V6" stroke="currentColor" stroke-width="2"/>
              <path d="M8 6V4C8 3 9 2 10 2H14C15 2 16 3 16 4V6" stroke="currentColor" stroke-width="2"/>
            </svg>
          </button>
        </div>
      </div>

      <div v-if="!loading && tasks.length === 0" class="empty-state">
        <div class="empty-icon">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <h3>暂无收集任务</h3>
        <p>点击上方"创建任务"开始创建你的第一个收集任务</p>
      </div>
    </div>

    <div v-if="total > pageSize" class="pagination">
      <button class="page-btn" :disabled="currentPage === 1" @click="changePage(currentPage - 1)">
        <svg viewBox="0 0 24 24" fill="none"><path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
      <div class="page-info">
        <span class="current">{{ currentPage }}</span> / <span>{{ totalPages }}</span>
      </div>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="changePage(currentPage + 1)">
        <svg viewBox="0 0 24 24" fill="none"><path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
    </div>

    <CreateTaskModal v-if="showCreateModal" @close="showCreateModal = false" @created="onTaskCreated" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { getTaskList, deleteTask as deleteTaskApi, toggleTaskStatus } from "@/api/task";
import CreateTaskModal from "@/components/CreateTaskModal.vue";

const router = useRouter();
const tasks = ref([]);
const total = ref(0);
const loading = ref(false);
const currentPage = ref(1);
const pageSize = ref(12);
const showCreateModal = ref(false);
const totalPages = computed(() => Math.ceil(total.value / pageSize.value));

function getStatusClass(task) {
  if (task.status === "closed") return "status-closed";
  if (task.is_expired) return "status-expired";
  if (task.file_count >= task.max_file_count) return "status-full";
  return "status-active";
}

function getStatusLabel(task) {
  if (task.status === "closed") return "已关闭";
  if (task.is_expired) return "已截止";
  if (task.file_count >= task.max_file_count) return "已满";
  return "进行中";
}

function fetchTasks(page = 1) {
  loading.value = true;
  getTaskList({ page, page_size: pageSize.value })
    .then((res) => {
      tasks.value = res.data.items;
      total.value = res.data.total;
      currentPage.value = page;
    })
    .catch((err) => ElMessage.error(err.message || "加载失败"))
    .finally(() => (loading.value = false));
}

function changePage(p) { fetchTasks(p); }

function goToDetail(id) { router.push(`/tasks/${id}`); }

function copyLink(task) {
  const url = `${window.location.origin}/c/${task.task_code}`;
  navigator.clipboard.writeText(url).then(() => {
    ElMessage.success("链接已复制到剪贴板");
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

async function handleToggle(task) {
  try {
    await toggleTaskStatus(task.id);
    ElMessage.success("操作成功");
    fetchTasks(currentPage.value);
  } catch (err) {
    ElMessage.error(err.message || "操作失败");
  }
}

async function confirmDelete(task) {
  try {
    await ElMessageBox.confirm(`确定要删除任务 "${task.title}" 吗？`, "确认删除", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "warning",
    });
    await deleteTaskApi(task.id);
    ElMessage.success("删除成功");
    fetchTasks(currentPage.value);
  } catch (err) {
    if (err !== "cancel") ElMessage.error(err.message || "删除失败");
  }
}

function onTaskCreated() {
  showCreateModal.value = false;
  fetchTasks(1);
}

onMounted(() => fetchTasks(1));
</script>

<style lang="scss" scoped>
.tasks-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-4);
  flex-wrap: wrap;
}

.header-left {
  flex: 1;
  min-width: 0;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.page-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
}

.create-btn {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-5);
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  transition: all var(--transition-fast);

  svg {
    width: 18px;
    height: 18px;
  }

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5);
  }
}

.tasks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: var(--space-4);

  @media (min-width: 768px) {
    gap: var(--space-5);
  }
}

.task-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-xl);
  padding: var(--space-5);
  box-shadow: var(--shadow-sm);
  cursor: pointer;
  transition: all var(--transition-base);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  position: relative;

  &:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-lg);
    border-color: var(--primary-color);
  }
}

.card-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-2);
}

.task-title {
  font-size: 17px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  flex: 1;
  min-width: 0;
  word-break: break-word;
}

.status-tag {
  flex-shrink: 0;
  padding: 3px 10px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 600;

  &.status-active {
    background: rgba(16, 185, 129, 0.1);
    color: var(--success-color);
  }
  &.status-closed {
    background: rgba(156, 163, 175, 0.15);
    color: var(--text-tertiary);
  }
  &.status-expired {
    background: rgba(239, 68, 68, 0.1);
    color: var(--danger-color);
  }
  &.status-full {
    background: rgba(245, 158, 11, 0.1);
    color: var(--warning-color);
  }
}

.task-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.task-info {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
  font-size: 12px;
  color: var(--text-secondary);
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;

  svg {
    width: 14px;
    height: 14px;
    color: var(--primary-color);
  }
}

.card-actions {
  display: flex;
  gap: var(--space-2);
  padding-top: var(--space-3);
  border-top: 1px solid var(--border-light);
  margin-top: auto;
}

.action-btn {
  flex: 1;
  padding: var(--space-2) var(--space-3);
  background: var(--bg-secondary);
  border: none;
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);

  svg {
    width: 16px;
    height: 16px;
    color: var(--text-secondary);
  }

  &:hover {
    background: var(--primary-color);
    svg { color: white; }
  }

  &.link-btn {
    background: rgba(37, 99, 235, 0.08);
    svg { color: var(--primary-color); }
    &:hover {
      background: var(--primary-color);
      svg { color: white; }
    }
  }

  &.danger {
    &:hover {
      background: var(--danger-color);
      svg { color: white; }
    }
  }
}

.empty-state {
  grid-column: 1 / -1;
  padding: var(--space-12) var(--space-4);
  text-align: center;

  .empty-icon {
    width: 64px;
    height: 64px;
    margin: 0 auto var(--space-4);
    background: var(--bg-secondary);
    border-radius: var(--radius-lg);
    display: flex;
    align-items: center;
    justify-content: center;

    svg {
      width: 32px;
      height: 32px;
      color: var(--text-tertiary);
    }
  }

  h3 {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
  }

  p {
    font-size: 14px;
    color: var(--text-secondary);
  }
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-4);
}

.page-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-card);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-sm);

  svg {
    width: 18px;
    height: 18px;
    color: var(--text-secondary);
  }

  &:hover:not(:disabled) {
    background: var(--primary-color);
    svg { color: white; }
  }

  &:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }
}

.page-info {
  font-size: 14px;
  color: var(--text-secondary);

  .current { font-weight: 600; color: var(--primary-color); }
}
</style>
