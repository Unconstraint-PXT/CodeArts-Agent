import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
  {
    path: '/student',
    component: () => import('../views/student/Layout.vue'),
    meta: { role: 'student' },
    children: [
      { path: '', redirect: '/student/certificates' },
      { path: 'certificates', name: 'StudentCerts', component: () => import('../views/student/Certificates.vue') },
      { path: 'certificates/:id', name: 'CertDetail', component: () => import('../views/student/CertDetail.vue') },
      { path: 'declarations', name: 'StudentDecls', component: () => import('../views/student/Declarations.vue') },
      { path: 'declarations/:id', name: 'DeclDetail', component: () => import('../views/student/DeclDetail.vue') },
      { path: 'declarations/generate', name: 'DeclGenerate', component: () => import('../views/student/DeclGenerate.vue') },
    ],
  },
  {
    path: '/teacher',
    component: () => import('../views/teacher/Layout.vue'),
    meta: { role: 'teacher' },
    children: [
      { path: '', redirect: '/teacher/pending' },
      { path: 'pending', name: 'TeacherPending', component: () => import('../views/teacher/Pending.vue') },
      { path: 'audit/:id', name: 'TeacherAudit', component: () => import('../views/teacher/AuditDetail.vue') },
      { path: 'precheck', name: 'TeacherPrecheck', component: () => import('../views/teacher/Precheck.vue') },
      { path: 'ranking', name: 'TeacherRanking', component: () => import('../views/teacher/Ranking.vue') },
      { path: 'reports', name: 'TeacherReports', component: () => import('../views/teacher/Reports.vue') },
    ],
  },
  {
    path: '/admin',
    component: () => import('../views/admin/Layout.vue'),
    meta: { role: 'admin' },
    children: [
      { path: '', redirect: '/admin/rules' },
      { path: 'rules', name: 'AdminRules', component: () => import('../views/admin/Rules.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')
  if (to.path === '/login') {
    next()
    return
  }
  if (!token) {
    next('/login')
    return
  }
  if (to.meta.role && to.meta.role !== role) {
    next(`/${role}`)
    return
  }
  next()
})

export default router