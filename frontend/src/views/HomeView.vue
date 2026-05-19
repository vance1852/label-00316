<template>
  <div class="home-page">
    <FileUpload />
    <FileHistory />
  </div>
</template>

<script setup>
import FileUpload from "@/components/FileUpload.vue";
import FileHistory from "@/components/FileHistory.vue";
</script>

<style lang="scss" scoped>
.home-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);

  @media (min-width: 768px) {
    gap: var(--space-8);
  }
}
</style>
