<template>
  <div class="modal-overlay" @click="$emit('close')">
    <div class="modal-content" @click.stop>
      <div class="modal-header">
        <h2>创建收集任务</h2>
        <button class="close-btn" @click="$emit('close')">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M18 6L6 18M6 6L18 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </button>
      </div>

      <form @submit.prevent="handleSubmit" class="task-form">
        <div class="form-group">
          <label>任务标题 <span class="required">*</span></label>
          <input
            v-model="form.title"
            type="text"
            placeholder="例如：班级作业收集"
            class="form-input"
            required
          />
        </div>

        <div class="form-group">
          <label>描述说明</label>
          <textarea
            v-model="form.description"
            placeholder="告诉大家需要上传什么内容..."
            class="form-textarea"
            rows="3"
          ></textarea>
        </div>

        <div class="form-group">
          <label>截止时间 <span class="required">*</span></label>
          <input
            v-model="form.deadline"
            type="datetime-local"
            class="form-input"
            required
          />
        </div>

        <div class="form-group">
          <label>允许的文件类型 <span class="required">*</span></label>
          <div class="type-options">
            <label
              v-for="t in typeOptions"
              :key="t.value"
              class="type-option"
              :class="{ active: form.allowed_types.includes(t.value) }"
            >
              <input
                type="checkbox"
                :value="t.value"
                v-model="selectedTypes"
              />
              <span>{{ t.label }}</span>
            </label>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>单文件大小限制 <span class="required">*</span></label>
            <select v-model="form.max_file_size" class="form-input" required>
              <option :value="10 * 1024 * 1024">10 MB</option>
              <option :value="50 * 1024 * 1024" selected>50 MB</option>
              <option :value="100 * 1024 * 1024">100 MB</option>
            </select>
          </div>

          <div class="form-group">
            <label>最大文件数 <span class="required">*</span></label>
            <input
              v-model.number="form.max_file_count"
              type="number"
              min="1"
              max="9999"
              class="form-input"
              required
            />
          </div>
        </div>

        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>

        <div class="form-actions">
          <button type="button" class="btn-cancel" @click="$emit('close')">取消</button>
          <button type="submit" class="btn-submit" :disabled="submitting">
            {{ submitting ? '创建中...' : '创建任务' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { ElMessage } from "element-plus";
import { createTask } from "@/api/task";

const emit = defineEmits(["close", "created"]);

const typeOptions = [
  { value: "image", label: "图片" },
  { value: "document", label: "文档" },
  { value: "video", label: "视频" },
  { value: "audio", label: "音频" },
  { value: "archive", label: "压缩包" },
  { value: "all", label: "全部" },
];

const form = ref({
  title: "",
  description: "",
  deadline: "",
  allowed_types: "",
  max_file_size: 50 * 1024 * 1024,
  max_file_count: 100,
});

const selectedTypes = ref(["all"]);
const submitting = ref(false);
const errorMsg = ref("");
const prevTypes = ref(["all"]);

watch(selectedTypes, (newVal, oldVal) => {
  const allWasSelected = oldVal.includes("all");
  const allIsNewlyAdded = newVal.includes("all") && !allWasSelected;

  if (allIsNewlyAdded && newVal.length > 1) {
    selectedTypes.value = ["all"];
  } else if (newVal.includes("all") && newVal.length > 1 && allWasSelected) {
    const withoutAll = newVal.filter(t => t !== "all");
    selectedTypes.value = withoutAll;
    form.value.allowed_types = withoutAll.join(",");
    prevTypes.value = [...selectedTypes.value];
    return;
  } else if (newVal.length === 0) {
    form.value.allowed_types = "";
    prevTypes.value = [...selectedTypes.value];
    return;
  } else {
    form.value.allowed_types = newVal.join(",");
  }
  prevTypes.value = [...selectedTypes.value];
}, { deep: true });

watch(() => form.value.allowed_types, (val) => {
  if (val === "all") selectedTypes.value = ["all"];
});

function handleSubmit() {
  errorMsg.value = "";
  if (!form.value.title.trim()) {
    errorMsg.value = "请输入任务标题";
    return;
  }
  if (!form.value.deadline) {
    errorMsg.value = "请选择截止时间";
    return;
  }
  if (!form.value.allowed_types) {
    errorMsg.value = "请至少选择一种文件类型";
    return;
  }

  submitting.value = true;
  const payload = { ...form.value };
  if (payload.deadline) {
    payload.deadline = new Date(payload.deadline).toISOString();
  }

  createTask(payload)
    .then(() => {
      ElMessage.success("任务创建成功");
      emit("created");
    })
    .catch((err) => {
      errorMsg.value = err.message || "创建失败";
    })
    .finally(() => (submitting.value = false));
}
</script>

<style lang="scss" scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: var(--space-4);
}

.modal-content {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  width: 100%;
  max-width: 520px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: var(--shadow-xl);
}

.modal-header {
  padding: var(--space-5) var(--space-6);
  border-bottom: 1px solid var(--border-light);
  display: flex;
  align-items: center;
  justify-content: space-between;

  h2 {
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
  }
}

.close-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 16px;
    height: 16px;
    color: var(--text-secondary);
  }

  &:hover svg { color: var(--danger-color); }
}

.task-form {
  padding: var(--space-6);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;

  label {
    font-size: 13px;
    font-weight: 500;
    color: var(--text-primary);
  }

  .required { color: var(--danger-color); }
}

.form-row {
  display: flex;
  gap: var(--space-3);
}

.form-row .form-group {
  flex: 1;
}

.form-input {
  padding: var(--space-3) var(--space-4);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-primary);
  background: var(--bg-card);
  transition: border-color var(--transition-fast);

  &:focus {
    outline: none;
    border-color: var(--primary-color);
  }

  &::placeholder { color: var(--text-tertiary); }
}

.form-textarea {
  padding: var(--space-3) var(--space-4);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-primary);
  background: var(--bg-card);
  resize: vertical;
  transition: border-color var(--transition-fast);

  &:focus {
    outline: none;
    border-color: var(--primary-color);
  }

  &::placeholder { color: var(--text-tertiary); }
}

.type-options {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.type-option {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  cursor: pointer;
  font-size: 13px;
  color: var(--text-secondary);
  transition: all var(--transition-fast);

  input {
    display: none;
  }

  &.active {
    background: rgba(37, 99, 235, 0.08);
    border-color: var(--primary-color);
    color: var(--primary-color);
    font-weight: 500;
  }

  &:hover { border-color: var(--primary-color); }
}

.error-msg {
  padding: var(--space-3);
  background: rgba(239, 68, 68, 0.08);
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--danger-color);
}

.form-actions {
  display: flex;
  gap: var(--space-3);
  padding-top: var(--space-2);
}

.btn-cancel, .btn-submit {
  flex: 1;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-cancel {
  background: var(--bg-secondary);
  border: 1px solid var(--border-default);
  color: var(--text-secondary);

  &:hover { background: var(--bg-primary); }
}

.btn-submit {
  background: var(--primary-gradient);
  border: none;
  color: white;

  &:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  }

  &:disabled { opacity: 0.6; cursor: not-allowed; }
}
</style>
