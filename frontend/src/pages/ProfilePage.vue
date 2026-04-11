<template>
  <q-page class="profile-page">
    <q-card class="card-shadow">
      <q-banner>
        <div class="text-h4">个人信息</div>
      </q-banner>

      <q-card-section>
        <!-- 头像上传 -->
        <div class="flex flex-col items-center mb-6">
          <q-avatar size="120px" class="mb-4">
            <img v-if="user && user.avatar" :src="`http://127.0.0.1:8000${user.avatar}`" alt="Avatar" />
            <div v-else class="bg-gray-300 flex items-center justify-center text-gray-500">
              {{ user && user.name ? user.name.charAt(0) : 'U' }}
            </div>
          </q-avatar>

          <q-file
            v-model="avatarFile"
            label="上传头像"
            accept="image/*"
            @update:model-value="handleAvatarChange"
            class="w-64"
          >
            <template v-slot:prepend>
              <q-icon name="attach_file" />
            </template>
          </q-file>

          <q-banner v-if="avatarMessage" :type="avatarMessage.type" class="mt-2">
            {{ avatarMessage.text }}
          </q-banner>
        </div>

        <!-- 基本信息编辑 -->
        <div class="mb-8">
          <div class="text-h6 mb-4">基本信息</div>

          <q-form @submit="handleUpdateProfile" class="form-grid">
            <q-input
              v-model="form.name"
              label="姓名"
              :error="errors.name"
              error-message="请输入姓名"
            />

            <q-input
              v-model="form.email"
              label="邮箱"
              type="email"
              :error="errors.email"
              error-message="请输入有效的邮箱地址"
            />

            <q-input
              v-model="form.phone"
              label="电话"
              :error="errors.phone"
              :error-message="errors.phone && form.phone ? (form.phone.trim().length !== 11 ? '电话长度必须为11位' : '电话只能包含数字') : '请输入电话'"
            />

            <div class="col-span-full flex justify-end mt-4">
              <q-btn
                type="submit"
                color="primary"
                label="保存修改"
                :loading="updatingProfile"
                :disabled="updatingProfile"
              />
            </div>
          </q-form>


        </div>

        <!-- 密码修改 -->
        <div>
          <div class="text-h6 mb-4">修改密码</div>

          <q-form @submit="handleChangePassword" class="form-grid">
            <q-input
              v-model="passwordForm.old_password"
              label="旧密码"
              type="password"
              :error="passwordErrors.old_password"
              :error-message="passwordErrors.old_password && passwordForm.old_password ? '旧密码输入错误，请重新输入' : '请输入旧密码'"
            />

            <q-input
              v-model="passwordForm.new_password"
              label="新密码"
              type="password"
              :error="passwordErrors.new_password"
              error-message="新密码至少6个字符"
            />

            <q-input
              v-model="passwordForm.confirm_password"
              label="确认新密码"
              type="password"
              :error="passwordErrors.confirm_password"
              error-message="两次输入的密码不一致"
            />

            <div class="col-span-full flex justify-end mt-4">
              <q-btn
                type="submit"
                color="primary"
                label="修改密码"
                :loading="changingPassword"
                :disabled="changingPassword"
              />
            </div>
          </q-form>


        </div>
      </q-card-section>
    </q-card>
  </q-page>
</template>

<script setup>

import { ref, onMounted } from 'vue'
import { useQuasar } from 'quasar'
import { useAuthStore } from '../stores/auth-store'

const authStore = useAuthStore()
const $q = useQuasar()

// 响应式数据
const user = ref({})
const avatarFile = ref(null)
const form = ref({
  name: '',
  email: '',
  phone: ''
})
const passwordForm = ref({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

// 错误信息
const errors = ref({
  name: false,
  email: false,
  phone: false
})
const passwordErrors = ref({
  old_password: false,
  new_password: false,
  confirm_password: false
})

// 状态
const uploadingAvatar = ref(false)
const updatingProfile = ref(false)
const changingPassword = ref(false)

// 消息提示
const avatarMessage = ref(null)


// 加载用户信息
onMounted(async () => {
  try {
    const userData = await authStore.fetchUser()
    user.value = userData
    form.value = {
      name: userData.name || '',
      email: userData.email || '',
      phone: userData.phone || ''
    }
  } catch (error) {
    console.error('加载用户信息失败:', error)
  }
})

// 处理头像上传
const handleAvatarChange = async (file) => {
  console.log("选择的文件:", file)
  if (!file) return

  uploadingAvatar.value = true
  avatarMessage.value = null

  try {
    const result = await authStore.uploadAvatar(file)
    console.log("上传返回结果:", result)
    user.value = authStore.user
    console.log("更新后的用户头像:", user.value.avatar)
    avatarMessage.value = {
      type: 'positive',
      text: '头像上传成功'
    }
  } catch (error) {
    console.error("上传头像错误:", error)
    avatarMessage.value = {
      type: 'negative',
      text: error.message
    }
  } finally {
    uploadingAvatar.value = false
  }
}

// 验证基本信息表单
const validateProfileForm = () => {
  let isValid = true

  errors.value = {
    name: !form.value.name || !form.value.name.trim(),
    email: !form.value.email || !form.value.email.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.value.email),
    phone: !form.value.phone || !form.value.phone.trim() || !/^\d+$/.test(form.value.phone) || form.value.phone.trim().length !== 11
  }

  Object.values(errors.value).forEach(error => {
    if (error) isValid = false
  })

  return isValid
}

// 处理更新基本信息
const handleUpdateProfile = async () => {
  if (!validateProfileForm()) return

  updatingProfile.value = true

  try {
    await authStore.updateUser(form.value)
    user.value = authStore.user
    // 使用通知组件显示成功提示
    $q.notify({
      type: 'positive',
      message: '个人信息更新成功',
      icon: 'check_circle',
      timeout: 3000,
      position: 'top'
    })
  } catch (error) {
    $q.notify({
      type: 'negative',
      message: error.message,
      icon: 'error',
      timeout: 3000,
      position: 'top'
    })
  } finally {
    updatingProfile.value = false
  }
}

// 验证密码表单
const validatePasswordForm = () => {
  let isValid = true

  passwordErrors.value = {
    old_password: !passwordForm.value.old_password,
    new_password: !passwordForm.value.new_password || passwordForm.value.new_password.length < 6,
    confirm_password: passwordForm.value.new_password !== passwordForm.value.confirm_password
  }

  Object.values(passwordErrors.value).forEach(error => {
    if (error) isValid = false
  })

  return isValid
}

// 处理修改密码
const handleChangePassword = async () => {
  if (!validatePasswordForm()) return

  changingPassword.value = true
  // 重置旧密码错误状态
  passwordErrors.value.old_password = false

  try {
    await authStore.changePassword({
      old_password: passwordForm.value.old_password,
      new_password: passwordForm.value.new_password
    })

    // 清空密码表单
    passwordForm.value = {
      old_password: '',
      new_password: '',
      confirm_password: ''
    }

    // 使用通知组件显示成功提示
    $q.notify({
      type: 'positive',
      message: '密码修改成功',
      icon: 'check_circle',
      timeout: 3000,
      position: 'top'
    })
  } catch (error) {
    // 将旧密码错误作为输入框错误显示
    if (error.message.includes('旧密码')) {
      passwordErrors.value.old_password = true
    } else {
      $q.notify({
        type: 'negative',
        message: error.message,
        icon: 'error',
        timeout: 3000,
        position: 'top'
      })
    }
  } finally {
    changingPassword.value = false
  }
}
</script>

<style scoped>
.profile-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.col-span-full {
  grid-column: 1 / -1;
}

q-avatar img {
  object-fit: cover;
  border-radius: 50%;
}
</style>
