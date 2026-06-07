// 登录表单数据
const
loginForm = ref({
    username: '',
    password: ''
})

// 登录验证规则
const
rules = {
    username: [
        {required: true, message: '请输入用户名', trigger: 'blur'}
    ],
    password: [
        {required: true, message: '请输入密码', trigger: 'blur'},
        {min: 6, message: '密码长度不能少于6位', trigger: 'blur'}
    ]
}

// 登录处理函数
const
handleLogin = async () = > {
if (!loginFormRef.value)
return

await loginFormRef.value.validate((valid) = > {
if (valid)
{
    loading.value = true
login(loginForm.value)
.then(res= > {
// 保存
token
和用户信息
localStorage.setItem('token', res.data.token)
localStorage.setItem('user', JSON.stringify(res.data.user))

// 根据角色跳转
if (res.data.user.role === 'admin')
{
    router.push('/admin')
} else {
    router.push('/student')
}
})
.finally(() = > {
loading.value = false
})
}
})
}