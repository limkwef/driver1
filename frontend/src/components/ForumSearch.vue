<template>
  <div class="forum-search">
    <q-input
      v-model="searchQuery"
      outlined
      dense
      placeholder="搜索..."
      :debounce="300"
      @update:model-value="handleSearch"
    >
      <template v-slot:prepend>
        <q-icon name="search" />
      </template>
      <template v-slot:append>
        <q-btn
          v-if="searchQuery"
          icon="clear"
          flat
          round
          dense
          @click="clearSearch"
        />
      </template>
    </q-input>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const searchQuery = ref('')

const emit = defineEmits(['search'])

const handleSearch = () => {
  emit('search', searchQuery.value)
}

const clearSearch = () => {
  searchQuery.value = ''
  emit('search', '')
}
</script>

<style scoped>
.forum-search {
  margin-bottom: 20px;
}
</style>