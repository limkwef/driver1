<template>
  <transition name="fade">
    <div v-if="loadingService.loading" class="global-loading-overlay">
      <div class="loading-content">
        <q-spinner size="50px" color="primary" />
        <div class="loading-message">{{ loadingService.message }}</div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import loadingService from 'src/services/loading-service'
</script>

<style scoped>
.global-loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.loading-message {
  font-size: 16px;
  color: #666;
  font-weight: 500;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
