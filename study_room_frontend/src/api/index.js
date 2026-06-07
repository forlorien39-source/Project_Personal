import request from '@/utils/request'

// 用户登录
export function login(data) {
  return request({
    url: '/login/',
    method: 'post',
    data
  })
}

// 获取当前用户信息
export function getCurrentUser() {
  return request({
    url: '/current-user/',
    method: 'get'
  })
}

// 获取自习室列表
export function getStudyRooms(params) {
  return request({
    url: '/study-rooms/',
    method: 'get',
    params
  })
}

// 获取楼栋列表
export function getBuildings() {
  return request({
    url: '/study-rooms/buildings/',
    method: 'get'
  })
}

// 获取楼层列表
export function getFloors(building) {
  return request({
    url: '/study-rooms/floors/',
    method: 'get',
    params: { building }
  })
}

// 创建自习室
export function createStudyRoom(data) {
  return request({
    url: '/study-rooms/',
    method: 'post',
    data
  })
}

// 更新自习室
export function updateStudyRoom(id, data) {
  return request({
    url: `/study-rooms/${id}/`,
    method: 'put',
    data
  })
}

// 删除自习室
export function deleteStudyRoom(id) {
  return request({
    url: `/study-rooms/${id}/`,
    method: 'delete'
  })
}

// 切换自习室状态（启用/禁用）
export function toggleStudyRoomStatus(id) {
  return request({
    url: `/study-rooms/${id}/toggle_status/`,
    method: 'post'
  })
}

// 获取座位列表
export function getSeats(params) {
  return request({
    url: '/seats/',
    method: 'get',
    params
  })
}

// 获取座位可用时间
export function getSeatAvailableTimes(id, date) {
  return request({
    url: `/seats/${id}/available_times/`,
    method: 'get',
    params: { date }
  })
}

// 创建座位
export function createSeat(data) {
  return request({
    url: '/seats/',
    method: 'post',
    data
  })
}

// 更新座位
export function updateSeat(id, data) {
  return request({
    url: `/seats/${id}/`,
    method: 'patch',
    data
  })
}

// 删除座位
export function deleteSeat(id) {
  return request({
    url: `/seats/${id}/`,
    method: 'delete'
  })
}

// 切换座位状态（启用/禁用）
export function toggleSeatStatus(id) {
  return request({
    url: `/seats/${id}/toggle_status/`,
    method: 'post'
  })
}

// 获取座位预约二维码URL
export function getSeatBookingQR(id) {
  return request({
    url: `/seats/${id}/get_booking_url/`,
    method: 'get'
  })
}

// 获取座位签到二维码URL
export function getSeatCheckInQR(id) {
  return request({
    url: `/seats/${id}/get_checkin_url/`,
    method: 'get'
  })
}

// 获取预约列表
export function getBookings(params) {
  return request({
    url: '/bookings/',
    method: 'get',
    params
  })
}

// 创建预约
export function createBooking(data) {
  return request({
    url: '/bookings/',
    method: 'post',
    data
  })
}

// 签到
export function checkInBooking(id) {
  return request({
    url: `/bookings/${id}/check_in/`,
    method: 'post'
  })
}

// 签退
export function checkOutBooking(id) {
  return request({
    url: `/bookings/${id}/check_out/`,
    method: 'post'
  })
}

// 临时离开
export function tempLeaveBooking(id) {
  return request({
    url: `/bookings/${id}/temp_leave/`,
    method: 'post'
  })
}

// 继续使用
export function continueUseBooking(id) {
  return request({
    url: `/bookings/${id}/continue_use/`,
    method: 'post'
  })
}

// 取消预约
export function cancelBooking(id) {
  return request({
    url: `/bookings/${id}/cancel/`,
    method: 'post'
  })
}

// 获取用户列表
export function getUsers(params) {
  return request({
    url: '/users/',
    method: 'get',
    params
  })
}

// 创建用户
export function createUser(data) {
  return request({
    url: '/users/',
    method: 'post',
    data
  })
}

// 更新用户
export function updateUser(id, data) {
  return request({
    url: `/users/${id}/`,
    method: 'patch',  // 使用 patch 进行部分更新
    data
  })
}

// 删除用户
export function deleteUser(id) {
  return request({
    url: `/users/${id}/`,
    method: 'delete'
  })
}

// 获取违规记录列表
export function getViolations(params) {
  return request({
    url: '/violations/',
    method: 'get',
    params
  })
}

// 创建违规记录
export function createViolation(data) {
  return request({
    url: '/violations/',
    method: 'post',
    data
  })
}

// 删除违规记录
export function deleteViolation(id) {
  return request({
    url: `/violations/${id}/`,
    method: 'delete'
  })
}

// 获取系统配置
export function getSystemConfig() {
  return request({
    url: '/system-config/',
    method: 'get'
  })
}

// 更新系统配置
export function updateSystemConfig(id, data) {
  return request({
    url: `/system-config/${id}/`,
    method: 'put',
    data
  })
}

// 获取统计数据
export function getStatistics() {
  return request({
    url: '/statistics/',
    method: 'get'
  })
}

// 获取通知列表
export function getNotifications(params) {
  return request({
    url: '/notifications/',
    method: 'get',
    params
  })
}

// 标记通知为已读
export function markNotificationRead(id) {
  return request({
    url: `/notifications/${id}/mark_read/`,
    method: 'post'
  })
}

// 标记所有通知为已读
export function markAllNotificationsRead() {
  return request({
    url: '/notifications/mark_all_read/',
    method: 'post'
  })
}

// 获取未读通知数量
export function getUnreadCount() {
  return request({
    url: '/notifications/unread_count/',
    method: 'get'
  })
}

// 获取清理申请列表
export function getCleanupRequests(params) {
  return request({
    url: '/cleanup-requests/',
    method: 'get',
    params
  })
}

// 创建清理申请
export function createCleanupRequest(data) {
  return request({
    url: '/cleanup-requests/',
    method: 'post',
    data
  })
}

// 受理清理申请
export function acceptCleanupRequest(id, data) {
  return request({
    url: `/cleanup-requests/${id}/accept/`,
    method: 'post',
    data
  })
}

// 拒绝清理申请
export function rejectCleanupRequest(id, data) {
  return request({
    url: `/cleanup-requests/${id}/reject/`,
    method: 'post',
    data
  })
}
