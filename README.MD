# GridDoc
在小型项目中实现markdown + 代码注释 ---->  解析成各种形式的网页，文档的框架

## 功能
- [OnGoing] 一键打包Grid项目帮助文档
- [OnGoing] 生成二进制docx,pdf等其他形式文档

## 外网框架开发
安装vitepress 依赖
```shell
#安装依赖
npm install
```
移植进内网
```shell
# 打包依赖
tar -czf node_modules.tar.gz node_modules
# 复制进内网开发根目录，解压依赖
tar -xzf node_modules.tar.gz
```

### 框架简介
使用vitepress + TypeScript 搭建静态文档网站
> 参阅 https://vitepress.dev/

## 内网
### 初次使用
FTP下载安装`0.常用软件/node-v24.14.0-x64.msi`，添加环境变量`C:\Program Files\nodejs\`

拉取文档项目 `git clone 192.168.2.4/xxxxx/ZFGrid-Docs`

### 日常文档更新流程
- 本地启动vitepress dev服务器 `npx.cmd vitepress dev`, 输入如下。
![alt text](vitepress-dev.png)
`http://localhost:5173/`即为本地网站，你可以在这里实时查看修改文档后，网站显示情况。

- 写好文档后，本地先测试网站打包是否通过
    ```shell
    npx.cmd vitepress build
    ```

- 通过后提交文档，文档仓库自动执行流水线发布网站。





