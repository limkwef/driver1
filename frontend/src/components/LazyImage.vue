<template>
  <q-img
    :src="src"
    :alt="alt"
    :width="width"
    :height="height"
    :fit="fit"
    :loading="loading"
    :error="error"
    lazy
  />
</template>

<script setup>
defineProps({
  src: {
    type: String,
    required: true
  },
  alt: {
    type: String,
    default: ''
  },
  width: {
    type: [String, Number],
    default: '100%'
  },
  height: {
    type: [String, Number],
    default: 'auto'
  },
  fit: {
    type: String,
    default: 'cover'
  },
  loading: {
    type: String,
    default: 'Loading...'
  },
  error: {
    type: String,
    default: 'Error loading image'
  }
})
</script>

<style scoped>
/* 可以添加自定义样式 */
</style>