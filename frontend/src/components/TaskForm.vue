<template>
  <Teleport to="body">
    <Transition name="modal">
      <div class="modal-overlay" @click.self="emit('close')">
        <div class="modal-content">
          <div class="modal-header">
            <h2>创建收集任务</h2>
            <button class="close-btn" @click="emit('close')">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M18 6L6 18M6 6L18 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
          
          <div class="modal-body">
            <form @submit.prevent="handleSubmit">
              <div class="form-group">
                <label class="form-label">任务标题 <span class="required">*</span></label>
                <input 
                  v-model="form.title" 
                  type="text" 
                  class="form-input"
                  placeholder="请输入任务标题"
                  maxlength="200"
                />
              </div>
              
              <div class="form-group">
                <label class="form-label">描述说明</label>
                <textarea 
                  v-model="form.description" 
                  class="form-textarea"
                  placeholder="请输入任务描述说明（可选）"
                  rows="3"
                ></textarea>
              </div>
              
              <div class="form-row">
                <div class="form-group flex-1">
                  <label class="form-label">截止时间</label>
                  <input 
                    v-model="form.deadline" 
                    type="datetime-local" 
                    class="form-input"
                    :min="minDateTime"
                  />
                  <span class="form-hint">不设置则无截止时间</span>
                </div>
                
                <div class="form-group flex-1">
                  <label class="form-label">最大收集数量</label>
                  <input 
                    v-model.number="form.max_file_count" 
                    type="number" 
                    class="form-input"
                    placeholder="0"
                    min="0"
                  />
                  <span class="form-hint">0 表示不限制</span>
                </div>
              </div>
              
              <div class="form-group">
                <label class="form-label">允许的文件类型</label>
                <div class="checkbox-group">
                  <label 
                    v-for="type in fileTypeOptions" 
                    :key="type.value" 
                    class="checkbox-item"
                  >
                    <input 
                      type="checkbox" 
                      :value="type.value"
                      v-model="form.allowed_file_types"
                      :disabled="type.value !== 'all' && form.allowed_file_types.includes('all')"
                    />
                    <span class="checkbox-custom"></span>
                    <span class="checkbox-label">{{ type.label }}</span>
                  </label>
                </div>
              </div>
              
              <div class="form-group">
                <label class="form-label">单文件大小限制</label>
                <div class="radio-group">
                  <label 
                    v-for="size in sizeOptions" 
                    :key="size.value" 
                    class="radio-item"
                  >
                    <input 
                      type="radio" 
                      :value="size.value"
                      v-model="form.max_file_size"
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label">{{ size.label }}</span>
                  </label>
                </div>
              </div>
              
              <div class="form-actions">
                <button type="button" class="btn-cancel" @click="emit('close')">
                  取消
                </button>
                <button type="submit" class="btn-submit" :disabled="submitting">
                  <span v-if="submitting" class="loading-spinner"></span>
                  {{ submitting ? '创建中...' : '创建任务' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useTaskStore } from '@/stores/task'

const emit = defineEmits(['close', 'success'])

const taskStore = useTaskStore()
const submitting = ref(false)

const fileTypeOptions = [
  { value: 'all', label: '全部类型' },
  { value: 'image', label: '图片' },
  { value: 'document', label: '文档' },
  { value: 'video', label: '视频' },
  { value: 'audio', label: '音频' },
  { value: 'archive', label: '压缩包' },
]

const sizeOptions = [
  { value: 10 * 1024 * 1024, label: '10 MB' },
  { value: 50 * 1024 * 1024, label: '50 MB' },
  { value: 100 * 1024 * 1024, label: '100 MB' },
]

const form = reactive({
  title: '',
  description: '',
  deadline: '',
  allowed_file_types: ['all'],
  max_file_size: 100 * 1024 * 1024,
  max_file_count: 0,
})

const minDateTime = computed(() => {
  const now = new Date()
  now.setMinutes(now.getMinutes() - now.getTimezoneOffset())
  return now.toISOString().slice(0, 16)
})

async function handleSubmit() {
  if (!form.title.trim()) {
    ElMessage.error('请输入任务标题')
    return
  }
  
  submitting.value = true
  
  try {
    const data = {
      title: form.title.trim(),
      description: form.description.trim(),
      max_file_size: form.max_file_size,
      max_file_count: form.max_file_count,
      allowed_file_types: form.allowed_file_types,
    }
    
    if (form.deadline) {
      data.deadline = new Date(form.deadline).toISOString()
    }
    
    await taskStore.createNewTask(data)
    ElMessage.success('创建成功')
    emit('success')
  } catch (e) {
    ElMessage.error(e.message || '创建失败')
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: var(--space-4);
}

.modal-content {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  max-width: 560px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-2xl);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-5) var(--space-6);
  border-bottom: 1px solid var(--border-light);
  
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
  background: transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  
  svg {
    width: 18px;
    height: 18px;
    color: var(--text-secondary);
  }
  
  &:hover {
    background: var(--bg-secondary);
    
    svg {
      color: var(--text-primary);
    }
  }
}

.modal-body {
  padding: var(--space-6);
  overflow-y: auto;
}

.form-group {
  margin-bottom: var(--space-5);
  
  &.flex-1 {
    flex: 1;
  }
}

.form-row {
  display: flex;
  gap: var(--space-4);
}

.form-label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
  
  .required {
    color: var(--danger-color);
  }
}

.form-input,
.form-textarea {
  width: 100%;
  padding: var(--space-3) var(--space-4);
  background: var(--bg-secondary);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-primary);
  transition: all var(--transition-fast);
  font-family: inherit;
  
  &:focus {
    outline: none;
    border-color: var(--primary-color);
    background: var(--bg-card);
  }
  
  &::placeholder {
    color: var(--text-tertiary);
  }
}

.form-textarea {
  resize: vertical;
  min-height: 80px;
}

.form-hint {
  display: block;
  font-size: 11px;
  color: var(--text-tertiary);
  margin-top: var(--space-1);
}

.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  cursor: pointer;
  padding: var(--space-2) var(--space-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  transition: all var(--transition-fast);
  
  &:has(input:checked) {
    background: rgba(37, 99, 235, 0.1);
  }
  
  &:has(input:disabled) {
    opacity: 0.5;
    cursor: not-allowed;
  }
  
  input {
    display: none;
  }
}

.checkbox-custom {
  width: 16px;
  height: 16px;
  border: 2px solid var(--border-default);
  border-radius: var(--radius-sm);
  position: relative;
  flex-shrink: 0;
  transition: all var(--transition-fast);
  
  input:checked + & {
    border-color: var(--primary-color);
    background: var(--primary-color);
    
    &::after {
      content: '';
      position: absolute;
      top: 1px;
      left: 4px;
      width: 5px;
      height: 9px;
      border: solid white;
      border-width: 0 2px 2px 0;
      transform: rotate(45deg);
    }
  }
}

.checkbox-label {
  font-size: 13px;
  color: var(--text-primary);
}

.radio-group {
  display: flex;
  gap: var(--space-4);
}

.radio-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  cursor: pointer;
  
  input {
    display: none;
  }
}

.radio-custom {
  width: 16px;
  height: 16px;
  border: 2px solid var(--border-default);
  border-radius: 50%;
  position: relative;
  flex-shrink: 0;
  transition: all var(--transition-fast);
  
  input:checked + & {
    border-color: var(--primary-color);
    
    &::after {
      content: '';
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      width: 8px;
      height: 8px;
      background: var(--primary-color);
      border-radius: 50%;
    }
  }
}

.radio-label {
  font-size: 13px;
  color: var(--text-primary);
}

.form-actions {
  display: flex;
  gap: var(--space-3);
  margin-top: var(--space-6);
  padding-top: var(--space-4);
  border-top: 1px solid var(--border-light);
}

.btn-cancel,
.btn-submit {
  flex: 1;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
}

.btn-cancel {
  background: var(--bg-secondary);
  border: 1px solid var(--border-default);
  color: var(--text-secondary);
  
  &:hover {
    background: var(--bg-primary);
  }
}

.btn-submit {
  background: var(--primary-gradient);
  border: none;
  color: white;
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  
  &:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.modal-enter-active,
.modal-leave-active {
  transition: all var(--transition-base);
  
  .modal-content {
    transition: all var(--transition-base);
  }
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
  
  .modal-content {
    transform: scale(0.95) translateY(10px);
  }
}
</style>
