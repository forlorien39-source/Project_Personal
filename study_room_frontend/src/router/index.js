import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  // 学生端路由
  {
    path: '/student',
    name: 'StudentLayout',
    component: () => import('../layouts/StudentLayout.vue'),
    meta: { requiresAuth: true, role: 'student' },
    children: [
      {
        path: '',
        redirect: '/student/seats'
      },
      {
        path: 'seats',
        name: 'StudentSeats',
        component: () => import('../views/student/Seats.vue')
      },
      {
        path: 'bookings',
        name: 'StudentBookings',
        component: () => import('../views/student/Bookings.vue')
      },
      {
        path: 'profile',
        name: 'StudentProfile',
        component: () => import('../views/student/Profile.vue')
      }
    ]
  },
  // 管理员端路由
  {
    path: '/admin',
    name: 'AdminLayout',
    component: () => import('../layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      {
        path: '',
        redirect: '/admin/dashboard'
      },
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: () => import('../views/admin/Dashboard.vue')
      },
      {
        path: 'study-rooms',
        name: 'AdminStudyRooms',
        component: () => import('../views/admin/StudyRooms.vue')
      },
      {
        path: 'seats',
        name: 'AdminSeats',
        component: () => import('../views/admin/Seats.vue')
      },
      {
        path: 'students',
        name: 'AdminStudents',
        component: () => import('../views/admin/Students.vue')
      },
      {
        path: 'bookings',
        name: 'AdminBookings',
        component: () => import('../views/admin/Bookings.vue')
      },
      {
        path: 'violations',
        name: 'AdminViolations',
        component: () => import('../views/admin/Violations.vue')
      },
      {
        path: 'cleanup-requests',
        name: 'AdminCleanupRequests',
        component: () => import('../views/admin/CleanupRequests.vue')
      },
      {
        path: 'config',
        name: 'AdminConfig',
        component: () => import('../views/admin/Config.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const user = JSON.parse(localStorage.getItem('user') || '{}')

  if (to.meta.requiresAuth) {
    if (!token) {
      next('/login')
      return
    }
    
    // 角色验证
    if (to.meta.role && user.role !== to.meta.role) {
      if (user.role === 'admin') {
        next('/admin')
      } else {
        next('/student')
      }
      return
    }
  }

  next()
})

export default router
