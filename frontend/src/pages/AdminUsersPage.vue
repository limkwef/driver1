<template>
  <q-page class="admin-users-page">
    <div class="page-container">
      <div class="header">
        <h1>用户管理</h1>
        <q-btn
          color="primary"
          icon="arrow_back"
          label="返回"
          @click="goBack"
          class="back-btn"
        />
      </div>

      <q-card class="filter-card">
        <div class="filter-row">
          <q-select
            v-model="filters.status"
            label="用户状态"
            :options="statusOptions"
            emit-value
            map-options
            clearable
            class="filter-input"
            @update:model-value="loadUsers"
          />
          <q-select
            v-model="filters.role"
            label="用户角色"
            :options="roleOptions"
            emit-value
            map-options
            clearable
            class="filter-input"
            @update:model-value="loadUsers"
          />
        </div>
      </q-card>

      <!-- 批量操作工具栏 -->
      <q-card v-if="selectedUsers.length > 0" class="batch-actions-card">
        <div class="batch-actions">
          <span class="selected-count">已选择 {{ selectedUsers.length }} 个用户</span>
          <div class="batch-buttons">
            <q-btn
              dense
              icon="check_circle"
              label="批量启用"
              color="positive"
              size="sm"
              class="batch-btn"
              @click="batchUpdateStatus(true)"
            />
            <q-btn
              dense
              icon="block"
              label="批量禁用"
              color="negative"
              size="sm"
              class="batch-btn"
              @click="batchUpdateStatus(false)"
            />
            <q-btn
              dense
              icon="delete"
              label="批量删除"
              color="negative"
              size="sm"
              class="batch-btn"
              @click="confirmBatchDelete"
            />
          </div>
        </div>
      </q-card>

      <q-card class="users-card">
        <q-table
          :rows="users"
          :columns="columns"
          row-key="id"
          :loading="loading"
          v-model:selected="selectedUsers"
          selection="multiple"
          flat
          bordered
          class="users-table"
        >
          <template v-slot:body-cell-avatar="props">
            <q-td :props="props">
              <q-avatar
                v-if="props.row.avatar"
                :src="props.row.avatar.startsWith('http') ? props.row.avatar : `http://127.0.0.1:8000${props.row.avatar}`"
                size="40px"
                class="cursor-pointer"
                @click="goToUserProfile(props.row.id)"
              >
                <img :src="props.row.avatar.startsWith('http') ? props.row.avatar : `http://127.0.0.1:8000${props.row.avatar}`" />
              </q-avatar>
              <q-avatar
                v-else
                color="primary"
                text-color="white"
                size="40px"
                class="cursor-pointer"
                @click="goToUserProfile(props.row.id)"
              >
                {{ props.row.username.charAt(0).toUpperCase() }}
              </q-avatar>
            </q-td>
          </template>

          <template v-slot:body-cell-status="props">
            <q-td :props="props">
              <q-badge
                :color="props.row.status ? 'positive' : 'negative'"
                :label="props.row.status ? '启用' : '禁用'"
              />
            </q-td>
          </template>

          <template v-slot:body-cell-role="props">
            <q-td :props="props">
              <q-badge
                :color="props.row.role === 'admin' ? 'primary' : 'grey'"
                :label="props.row.role === 'admin' ? '管理员' : '普通用户'"
              />
            </q-td>
          </template>

          <template v-slot:body-cell-actions="props">
            <q-td :props="props">
              <div class="action-buttons">
                <q-btn
                  dense
                  :icon="props.row.status ? 'block' : 'check_circle'"
                  :label="props.row.status ? '禁用' : '启用'"
                  :color="props.row.status ? 'negative' : 'positive'"
                  size="sm"
                  class="action-btn"
                  @click="toggleUserStatus(props.row)"
                />
                <q-btn
                  dense
                  icon="swap_horiz"
                  :label="props.row.role === 'admin' ? '降为用户' : '升为管理员'"
                  color="primary"
                  size="sm"
                  class="action-btn"
                  @click="toggleUserRole(props.row)"
                />
                <q-btn
                  dense
                  icon="delete"
                  label="删除"
                  color="negative"
                  size="sm"
                  class="action-btn"
                  @click="confirmDeleteUser(props.row)"
                />
              </div>
            </q-td>
          </template>
        </q-table>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useAuthStore } from 'src/stores/auth-store'
import adminService from 'src/services/admin-service'

const router = useRouter()
const $q = useQuasar()
const authStore = useAuthStore()

const users = ref([])
const loading = ref(false)
const selectedUsers = ref([])
const filters = ref({
  status: null,
  role: null
})

const columns = [
  { name: 'avatar', label: '头像', field: 'avatar', align: 'center', style: 'width: 80px' },
  { name: 'username', label: '用户名', field: 'username', align: 'left' },
  { name: 'name', label: '姓名', field: 'name', align: 'left' },
  { name: 'email', label: '邮箱', field: 'email', align: 'left' },
  { name: 'status', label: '状态', field: 'status', align: 'center' },
  { name: 'role', label: '角色', field: 'role', align: 'center' },
  { name: 'actions', label: '操作', field: 'actions', align: 'center', style: 'width: 150px' }
]

const statusOptions = [
  { label: '启用', value: true },
  { label: '禁用', value: false }
]

const roleOptions = [
  { label: '管理员', value: 'admin' },
  { label: '普通用户', value: 'user' }
]

const loadUsers = async () => {
  loading.value = true
  try {
    const params = {}
    if (filters.value.status !== null) {
      params.status = filters.value.status
    }
    if (filters.value.role !== null) {
      params.role = filters.value.role
    }
    const response = await adminService.getUsers(params)
    users.value = response.data
  } catch (error) {
    console.error('加载用户列表失败:', error)
    $q.notify({
      type: 'negative',
      message: '加载用户列表失败',
      position: 'top'
    })
  } finally {
    loading.value = false
  }
}

const toggleUserStatus = async (user) => {
  try {
    await adminService.updateUserStatus(user.id, !user.status)
    user.status = !user.status
    $q.notify({
      type: 'positive',
      message: '用户状态更新成功',
      position: 'top'
    })
  } catch (error) {
    console.error('更新用户状态失败:', error)
    $q.notify({
      type: 'negative',
      message: '更新用户状态失败',
      position: 'top'
    })
  }
}

const toggleUserRole = async (user) => {
  try {
    const newRole = user.role === 'admin' ? 'user' : 'admin'
    await adminService.updateUserRole(user.id, newRole)
    user.role = newRole
    $q.notify({
      type: 'positive',
      message: '用户角色更新成功',
      position: 'top'
    })
  } catch (error) {
    console.error('更新用户角色失败:', error)
    $q.notify({
      type: 'negative',
      message: '更新用户角色失败',
      position: 'top'
    })
  }
}

const confirmDeleteUser = (user) => {
  $q.dialog({
    title: '确认删除',
    message: `确定要删除用户 "${user.username}" 吗？此操作不可恢复。`,
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await adminService.deleteUser(user.id)
      users.value = users.value.filter(u => u.id !== user.id)
      $q.notify({
        type: 'positive',
        message: '用户删除成功',
        position: 'top'
      })
    } catch (error) {
      console.error('删除用户失败:', error)
      $q.notify({
        type: 'negative',
        message: '删除用户失败',
        position: 'top'
      })
    }
  })
}

const goBack = () => {
  router.push('/admin/dashboard')
}

const goToUserProfile = (userId) => {
  router.push(`/forum/user/${userId}`)
}

const batchUpdateStatus = async (status) => {
  const userIds = selectedUsers.value.map(user => user.id)
  const action = status ? '启用' : '禁用'
  
  $q.dialog({
    title: '确认批量操作',
    message: `确定要批量${action} ${selectedUsers.value.length} 个用户吗？`,
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await adminService.batchUpdateUserStatus({ user_ids: userIds, status: status })
      selectedUsers.value.forEach(user => {
        user.status = status
      })
      selectedUsers.value = []
      $q.notify({
        type: 'positive',
        message: `批量${action}成功`,
        position: 'top'
      })
    } catch (error) {
      console.error('批量更新状态失败:', error)
      $q.notify({
        type: 'negative',
        message: `批量${action}失败`,
        position: 'top'
      })
    }
  })
}

const confirmBatchDelete = () => {
  const userIds = selectedUsers.value.map(user => user.id)
  
  $q.dialog({
    title: '确认批量删除',
    message: `确定要删除选中的 ${selectedUsers.value.length} 个用户吗？此操作不可恢复。`,
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await adminService.batchDeleteUsers({ user_ids: userIds })
      users.value = users.value.filter(user => !userIds.includes(user.id))
      selectedUsers.value = []
      $q.notify({
        type: 'positive',
        message: '批量删除成功',
        position: 'top'
      })
    } catch (error) {
      console.error('批量删除失败:', error)
      $q.notify({
        type: 'negative',
        message: '批量删除失败',
        position: 'top'
      })
    }
  })
}

onMounted(async () => {
  await authStore.fetchUser()
  if (!authStore.isAdmin) {
    router.push('/')
    return
  }
  loadUsers()
})
</script>

<style scoped>
.admin-users-page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 20px;
}

.page-container {
  max-width: 1400px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h1 {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.back-btn {
  min-width: 100px;
}

.filter-card {
  margin-bottom: 20px;
  padding: 20px;
}

.filter-row {
  display: flex;
  gap: 20px;
}

.filter-input {
  flex: 1;
}

.batch-actions-card {
  margin-bottom: 20px;
  padding: 15px;
  background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
  border-left: 4px solid #1976d2;
}

.batch-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.selected-count {
  font-size: 16px;
  font-weight: 600;
  color: #1976d2;
}

.batch-buttons {
  display: flex;
  gap: 10px;
}

.batch-btn {
  min-width: 100px;
  font-size: 13px;
  border-radius: 4px;
}

.users-card {
  padding: 20px;
}

.users-table {
  border-radius: 8px;
  overflow: hidden;
}

.action-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
  flex-wrap: wrap;
}

.action-btn {
  min-width: 80px;
  font-size: 12px;
  border-radius: 4px;
}

.cursor-pointer {
  cursor: pointer;
}
</style>
