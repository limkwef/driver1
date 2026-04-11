import api from './api-service'

export default {
  // 获取用户列表
  getUsers(params = {}) {
    return api.get('/admin/users', { params })
  },

  // 更新用户状态
  updateUserStatus(userId, status) {
    return api.put(`/admin/users/${userId}/status`, { status })
  },

  // 更新用户角色
  updateUserRole(userId, role) {
    return api.put(`/admin/users/${userId}/role`, { role })
  },

  // 删除用户
  deleteUser(userId) {
    return api.delete(`/admin/users/${userId}`)
  },

  // 批量更新用户状态
  batchUpdateUserStatus(data) {
    return api.post('/admin/users/batch/status', data)
  },

  // 批量删除用户
  batchDeleteUsers(data) {
    return api.post('/admin/users/batch/delete', data)
  },

  // 获取帖子列表
  getPosts(params = {}) {
    return api.get('/admin/posts', { params })
  },

  // 删除帖子
  deletePost(postId) {
    return api.delete(`/admin/posts/${postId}`)
  },

  // 批量删除帖子
  batchDeletePosts(data) {
    return api.post('/admin/posts/batch/delete', data)
  },

  // 获取仪表盘数据
  getDashboard() {
    return api.get('/admin/dashboard')
  }
}
