import { defineRouter } from '#q-app/wrappers'
import {
  createRouter,
  createMemoryHistory,
  createWebHistory,
  createWebHashHistory,
} from 'vue-router'
import routes from './routes'

/*
 * If not building with SSR mode, you can
 * directly export the Router instantiation;
 *
 * The function below can be async too; either use
 * async/await or return a Promise which resolves
 * with the Router instance.
 */

export default defineRouter(function (/* { store, ssrContext } */) {
  const createHistory = process.env.SERVER
    ? createMemoryHistory
    : process.env.VUE_ROUTER_MODE === 'history'
      ? createWebHistory
      : createWebHashHistory

  const Router = createRouter({
    scrollBehavior: () => ({ left: 0, top: 0 }),
    routes,

    // Leave this as is and make changes in quasar.conf.js instead!
    // quasar.conf.js -> build -> vueRouterMode
    // quasar.conf.js -> build -> publicPath
    history: createHistory(process.env.VUE_ROUTER_BASE),
  })

  // 路由守卫：检查用户是否已登录
  Router.beforeEach((to) => {
    const token = localStorage.getItem('token')
    const isAuthenticated = !!token

    // 如果访问登录或注册页面，且已登录，则重定向到首页
    if ((to.path === '/login' || to.path === '/register') && isAuthenticated) {
      return '/'
    }

    // 如果访问根路径，且未登录，则重定向到登录页
    if (to.path === '/' && !isAuthenticated) {
      return '/login'
    }

    // 如果访问需要认证的页面（非登录/注册/根路径），且未登录，则重定向到登录页
    if (to.path !== '/login' && to.path !== '/register' && to.path !== '/' && !isAuthenticated) {
      return '/login'
    }

    // 继续导航
  })

  return Router
})
