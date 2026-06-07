/**
 * 时间格式化工具函数
 */

/**
 * 格式化日期时间为 YYYY-MM-DD HH:mm
 * @param {string|Date} dateTimeStr - 日期时间字符串或Date对象
 * @returns {string} 格式化后的日期时间字符串
 */
export function formatDateTime(dateTimeStr) {
  if (!dateTimeStr) return '-'
  
  const date = new Date(dateTimeStr)
  
  // 检查是否为有效日期
  if (isNaN(date.getTime())) return '-'
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  
  return `${year}-${month}-${day} ${hours}:${minutes}`
}

/**
 * 格式化日期为 YYYY-MM-DD
 * @param {string|Date} dateStr - 日期字符串或Date对象
 * @returns {string} 格式化后的日期字符串
 */
export function formatDate(dateStr) {
  if (!dateStr) return '-'
  
  const date = new Date(dateStr)
  
  // 检查是否为有效日期
  if (isNaN(date.getTime())) return '-'
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  
  return `${year}-${month}-${day}`
}

/**
 * 格式化时间为 HH:mm:ss
 * @param {string|Date} dateTimeStr - 日期时间字符串或Date对象
 * @returns {string} 格式化后的时间字符串
 */
export function formatTime(dateTimeStr) {
  if (!dateTimeStr) return '-'
  
  const date = new Date(dateTimeStr)
  
  // 检查是否为有效日期
  if (isNaN(date.getTime())) return '-'
  
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  
  return `${hours}:${minutes}:${seconds}`
}

/**
 * 格式化日期时间为 YYYY-MM-DD HH:mm:ss
 * @param {string|Date} dateTimeStr - 日期时间字符串或Date对象
 * @returns {string} 格式化后的日期时间字符串
 */
export function formatDateTimeFull(dateTimeStr) {
  if (!dateTimeStr) return '-'
  
  const date = new Date(dateTimeStr)
  
  // 检查是否为有效日期
  if (isNaN(date.getTime())) return '-'
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  
  return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
}
