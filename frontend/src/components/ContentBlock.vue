<template>
  <div class="content-block-item">
    <!-- 文字块 -->
    <div v-if="block.type === 'text'" class="text-block">
      <q-input
        v-model="localContent"
        type="textarea"
        outlined
        rows="3"
        placeholder="输入文字内容..."
        @update:model-value="updateContent"
      />
    </div>

    <!-- 图片块 -->
    <div v-else-if="block.type === 'image'" class="image-block">
      <q-img
        :src="getMediaUrl(block.content)"
        style="max-height: 300px; object-fit: contain"
        class="rounded cursor-pointer"
        @click="previewMedia(block.content)"
      />
    </div>
    
    <!-- 视频块 -->
    <div v-else-if="block.type === 'video'" class="video-block">
      <video
        :src="getMediaUrl(block.content)"
        controls
        style="max-width: 100%; max-height: 400px"
        class="rounded"
      >
        您的浏览器不支持视频播放。
      </video>
    </div>

    <!-- 操作按钮 -->
    <div class="block-actions">
      <q-btn
        flat
        icon="arrow_upward"
        size="sm"
        :disable="index === 0"
        @click="moveUp"
      >
        <q-tooltip>上移</q-tooltip>
      </q-btn>
      <q-btn
        flat
        icon="arrow_downward"
        size="sm"
        :disable="index === totalBlocks - 1"
        @click="moveDown"
      >
        <q-tooltip>下移</q-tooltip>
      </q-btn>
      <q-btn
        flat
        icon="delete"
        color="negative"
        size="sm"
        @click="remove"
      >
        <q-tooltip>删除</q-tooltip>
      </q-btn>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  block: {
    type: Object,
    required: true
  },
  index: {
    type: Number,
    required: true
  },
  totalBlocks: {
    type: Number,
    required: true
  }
})

const emit = defineEmits(['update', 'moveUp', 'moveDown', 'remove', 'previewImage'])

const localContent = ref(props.block.content)

// 监听外部变化
watch(() => props.block.content, (newVal) => {
  localContent.value = newVal
})

const API_BASE_URL = 'http://127.0.0.1:8000'

const getMediaUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  return API_BASE_URL + url
}

const updateContent = () => {
  emit('update', { ...props.block, content: localContent.value })
}

const moveUp = () => {
  emit('moveUp', props.index)
}

const moveDown = () => {
  emit('moveDown', props.index)
}

const remove = () => {
  emit('remove', props.index)
}

// 预览媒体
const previewMedia = (url) => {
  // 这里可以通过emit或者其他方式打开预览
  // 暂时使用window.open
  window.open(getMediaUrl(url), '_blank')
}
</script>

<style scoped>
.content-block-item {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
  background: #fafafa;
}

.text-block {
  margin-bottom: 12px;
}

.image-block {
  margin-bottom: 12px;
  text-align: center;
}

.block-actions {
  display: flex;
  justify-content: center;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid #e0e0e0;
}
</style>