const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  lintOnSave: false,
  devServer: {
    port: 8080,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        timeout: 30000,
        ws: true,
        onError: function(err, req, res) {
          console.error('代理错误:', err.message);
        },
        onProxyReq: function(proxyReq, req, res) {
          console.log('代理请求:', req.method, req.url);
        }
      },
      '/media': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        timeout: 30000
      }
    }
  }
})
