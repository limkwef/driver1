<template>
  <div class="content-editor">
    <!-- 内容块列表 -->
    <div class="blocks-container">
      <ContentBlock
        v-for="(block, index) in blocks"
        :key="index"
        :block="block"
        :index="index"
        :total-blocks="blocks.length"
        @update="updateBlock(index, $event)"
        @moveUp="moveBlockUp(index)"
        @moveDown="moveBlockDown(index)"
        @remove="removeBlock(index)"
      />
    </div>

    <!-- 添加按钮 -->
    <div class="add-buttons">
      <q-btn
        outline
        icon="text_fields"
        label="添加文字"
        color="primary"
        class="q-mr-sm"
        @click="addTextBlock"
      />
      <q-btn
        outline
        icon="add_photo_alternate"
        label="添加图片"
        color="secondary"
        class="q-mr-sm"
        @click="triggerImageUpload"
      />
      <q-btn
        outline
        icon="video_library"
        label="添加视频"
        color="accent"
        @click="triggerVideoUpload"
      />
    </div>

    <!-- 图片上传输入框 -->
    <input
      ref="fileInput"
      type="file"
      accept="image/*"
      style="display: none"
      @change="handleImageUpload"
    />
    
    <!-- 视频上传输入框 -->
    <input
      ref="videoInput"
      type="file"
      accept="video/*"
      style="display: none"
      @change="handleVideoUpload"
    />
    
    <!-- 字数统计 -->
    <div class="word-count" :class="{ 'text-orange-500': totalWords > 800, 'text-red-500': totalWords > 1000 }">
      {{ totalWords }}/1000
      <span v-if="totalWords > 800" class="warning-text">{{ totalWords > 1000 ? '已超出字数限制' : '接近字数限制' }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { useQuasar } from 'quasar'
import axios from 'axios'
import ContentBlock from './ContentBlock.vue'

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['update:modelValue'])

const $q = useQuasar()
const fileInput = ref(null)
const videoInput = ref(null)
const blocks = ref(props.modelValue.length > 0 ? props.modelValue : [])

// 同步外部变化
watch(() => props.modelValue, (newVal) => {
  if (newVal && newVal.length > 0) {
    blocks.value = newVal
  }
}, { deep: true })

// 同步到外部
watch(blocks, (newVal) => {
  emit('update:modelValue', newVal)
}, { deep: true })

// 计算总字数
const totalWords = computed(() => {
  return blocks.value.reduce((total, block) => {
    if (block.type === 'text') {
      return total + (block.content || '').length
    }
    return total
  }, 0)
})

const addTextBlock = () => {
  blocks.value.push({
    type: 'text',
    content: '',
    order: blocks.value.length
  })
}

const triggerImageUpload = () => {
  fileInput.value.click()
}

const triggerVideoUpload = () => {
  videoInput.value.click()
}

const handleImageUpload = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  const formData = new FormData()
  formData.append('file', file)

  try {
    if ($q.loading) {
      $q.loading.show({ message: '上传中...' })
    }
    const response = await axios.post('/forum/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    // 添加图片块
    blocks.value.push({
      type: 'image',
      content: response.data.url,
      order: blocks.value.length
    })

    if ($q.notify) {
      $q.notify({
        type: 'positive',
        message: '图片上传成功'
      })
    }
  } catch (error) {
    console.error('上传图片失败:', error)
    if ($q.notify) {
      $q.notify({
        type: 'negative',
        message: '上传图片失败'
      })
    }
  } finally {
    if ($q.loading) {
      $q.loading.hide()
    }
    // 清空input，允许重复上传同一文件
    event.target.value = ''
  }
}

const handleVideoUpload = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  const formData = new FormData()
  formData.append('file', file)

  try {
    if ($q.loading) {
      $q.loading.show({ message: '视频上传中...' })
    }
    const response = await axios.post('/forum/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    // 添加视频块
    blocks.value.push({
      type: 'video',
      content: response.data.url,
      order: blocks.value.length
    })

    if ($q.notify) {
      $q.notify({
        type: 'positive',
        message: '视频上传成功'
      })
    }
  } catch (error) {
    console.error('上传视频失败:', error)
    if ($q.notify) {
      $q.notify({
        type: 'negative',
        message: '上传视频失败'
      })
    }
  } finally {
    if ($q.loading) {
      $q.loading.hide()
    }
    // 清空input，允许重复上传同一文件
    event.target.value = ''
  }
}

const updateBlock = (index, updatedBlock) => {
  blocks.value[index] = updatedBlock
}

const moveBlockUp = (index) => {
  if (index === 0) return
  const temp = blocks.value[index]
  blocks.value[index] = blocks.value[index - 1]
  blocks.value[index - 1] = temp
  // 更新order
  blocks.value[index].order = index
  blocks.value[index - 1].order = index - 1
}

const moveBlockDown = (index) => {
  if (index === blocks.value.length - 1) return
  const temp = blocks.value[index]
  blocks.value[index] = blocks.value[index + 1]
  blocks.value[index + 1] = temp
  // 更新order
  blocks.value[index].order = index
  blocks.value[index + 1].order = index + 1
}

const removeBlock = (index) => {
  blocks.value.splice(index, 1)
  // 重新计算order
  blocks.value.forEach((block, idx) => {
    block.order = idx
  })
}

// 初始化时如果没有块，添加一个默认的文字块
if (blocks.value.length === 0) {
  addTextBlock()
}
</script>

<style scoped>
.content-editor {
  width: 100%;
}

.blocks-container {
  margin-bottom: 16px;
}

.add-buttons {
  display: flex;
  justify-content: center;
  gap: 12px;
  padding: 16px;
  border: 2px dashed #e0e0e0;
  border-radius: 8px;
}

.word-count {
  text-align: right;
  font-size: 12px;
  margin-top: 8px;
  color: #666;
}

.warning-text {
  margin-left: 8px;
  font-size: 12px;
}
</style>