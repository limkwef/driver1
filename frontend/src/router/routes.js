const routes = [
  {
    path: '/login',
    component: () => import('pages/LoginPage.vue')
  },
  {
    path: '/register',
    component: () => import('pages/RegisterPage.vue')
  },
  {
    path: '/',
    component: () => import('layouts/MainLayout.vue'),
    children: [
      { path: '', component: () => import('pages/IndexPage.vue') },
      { path: '/profile', component: () => import('pages/ProfilePage.vue') },
      { path: '/questions', component: () => import('pages/QuestionsPage.vue') },
      { path: '/questions/:id', component: () => import('pages/QuestionDetailPage.vue') },
      { path: '/practice', component: () => import('pages/PracticePage.vue') },
      { path: '/practice-result', component: () => import('pages/PracticeResultPage.vue') },
      { path: '/wrong-questions', component: () => import('pages/WrongQuestionsPage.vue') },
      { path: '/favorites', component: () => import('pages/FavoritesPage.vue') },
      { path: '/practice-history', component: () => import('pages/PracticeHistoryPage.vue') },
      { path: '/exam', component: () => import('pages/ExamPage.vue') },
      { path: '/exam-session', component: () => import('pages/ExamSessionPage.vue') },
      { path: '/exam-result', component: () => import('pages/ExamResultPage.vue') },
      { path: '/exam-history', component: () => import('pages/ExamHistoryPage.vue') },
      { path: '/learning-report', component: () => import('pages/LearningReportPage.vue') },
      { path: '/forum', component: () => import('pages/ForumPage.vue') },
      { path: '/forum/my-posts', component: () => import('pages/MyPostsPage.vue') },
      { path: '/forum/my-comments', component: () => import('pages/MyCommentsPage.vue') },
      { path: '/forum/post/:id', component: () => import('pages/ForumPostDetailPage.vue') },
      { path: '/forum/user/:userId', component: () => import('pages/UserPostsPage.vue') },
      { path: '/forum/my-following', component: () => import('pages/MyFollowingPage.vue') },
      { path: '/forum/my-followers', component: () => import('pages/MyFollowersPage.vue') },
      { path: '/notifications', component: () => import('pages/NotificationsPage.vue') },
      { path: '/messages', component: () => import('pages/MessagesPage.vue') },
      { path: '/messages/conversation/:userId', component: () => import('pages/ConversationPage.vue') },
      { path: '/admin/dashboard', component: () => import('pages/AdminDashboardPage.vue') },
      { path: '/admin/users', component: () => import('pages/AdminUsersPage.vue') },
      { path: '/admin/posts', component: () => import('pages/AdminPostsPage.vue') }
    ]
  },
  // Always leave this as last one,
  // but you can also remove it
  {
    path: '/:catchAll(.*)*',
    component: () => import('pages/ErrorNotFound.vue')
  }
]

export default routes
