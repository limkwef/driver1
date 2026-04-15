import { ref, watch, onUnmounted } from 'vue'

const DRAFT_KEY = 'forum_post_draft'
const SAVE_INTERVAL = 30000 // 30秒自动保存

/**
 * 草稿管理 composable
 * @param initialData 初始数据
 * @returns 草稿相关方法和状态
 */
export function useDraft(initialData: any) {
  const draft = ref({ ...initialData })
  const hasDraft = ref(false)
  const saveTimeout = ref<number | null>(null)

  // 加载草稿
  const loadDraft = () => {
    try {
      const savedDraft = localStorage.getItem(DRAFT_KEY)
      if (savedDraft) {
        const parsedDraft = JSON.parse(savedDraft)
        // 检查草稿是否有效
        if (parsedDraft.title || (parsedDraft.content_blocks && parsedDraft.content_blocks.length > 0)) {
          draft.value = parsedDraft
          hasDraft.value = true
          return true
        }
      }
    } catch (error) {
      console.error('加载草稿失败:', error)
    }
    return false
  }

  // 保存草稿
  const saveDraft = () => {
    try {
      // 只有当有真实内容时才保存
      const hasRealContent = () => {
        // 检查标题是否有非空内容（去除空格）
        const hasTitle = draft.value.title && draft.value.title.trim().length > 0
        
        // 检查内容块是否有真实内容
        const hasContentBlocks = () => {
          if (!draft.value.content_blocks || draft.value.content_blocks.length === 0) {
            return false
          }
          
          // 检查每个内容块是否有真实内容
          for (const block of draft.value.content_blocks) {
            if (block.type === 'text' && block.content && block.content.trim().length > 0) {
              return true
            }
            if (block.type === 'image' && block.content) {
              return true
            }
            if (block.type === 'video' && block.content) {
              return true
            }
          }
          return false
        }
        
        // 检查是否选择了板块
        const hasCategory = draft.value.category_id !== null && draft.value.category_id !== undefined
        
        return hasTitle || hasContentBlocks() || hasCategory
      }
      
      if (hasRealContent()) {
        localStorage.setItem(DRAFT_KEY, JSON.stringify(draft.value))
        hasDraft.value = true
      } else {
        // 没有真实内容时，清空草稿
        clearDraft()
      }
    } catch (error) {
      console.error('保存草稿失败:', error)
    }
  }

  // 清空草稿
  const clearDraft = () => {
    try {
      localStorage.removeItem(DRAFT_KEY)
      draft.value = { ...initialData }
      hasDraft.value = false
    } catch (error) {
      console.error('清空草稿失败:', error)
    }
  }

  // 自动保存
  const setupAutoSave = () => {
    // 监听数据变化，延迟保存
    watch(
      () => draft.value,
      () => {
        if (saveTimeout.value) {
          window.clearTimeout(saveTimeout.value)
        }
        saveTimeout.value = window.setTimeout(saveDraft, 1000) // 输入停止后1秒保存
      },
      { deep: true }
    )

    // 定期自动保存
    const interval = setInterval(saveDraft, SAVE_INTERVAL)

    onUnmounted(() => {
      if (saveTimeout.value) {
        window.clearTimeout(saveTimeout.value)
      }
      clearInterval(interval)
    })
  }

  return {
    draft,
    hasDraft,
    loadDraft,
    saveDraft,
    clearDraft,
    setupAutoSave
  }
}