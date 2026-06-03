# 智能图书管理与借阅系统

## 项目简介
基于 PySide6 + SQLite 开发的桌面端图书管理系统，支持图书信息管理、借阅管理和统计查询。

## 运行环境
- Python 3.10+
- PySide6 >= 6.5.0

## 安装依赖
```bash
pip install -r requirements.txt
```

## 运行
```bash
python main.py
```

## 默认账号
| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |
| user | user123 | 普通用户 |

## 功能模块
### 图书管理（管理员）
- 图书信息的增删改查
- 按书名/作者/ISBN/分类搜索
- 图书封面图片上传

### 借阅管理
- 借书：选择借阅人和图书，自动扣减库存
- 还书：自动恢复库存，记录归还时间
- 借阅记录查询（支持按状态筛选）
- 管理员可查看全部记录，普通用户仅看自己的

### 统计查询
- 借阅次数排行榜
- 库存不足提醒（库存 <= 3）
- 逾期未还记录
- 用户借阅历史查询（管理员）
- 借阅排行导出CSV

## 项目结构
```
library_system/
├── main.py              # 程序入口
├── database.py          # 数据库管理（建表+所有SQL操作）
├── models.py            # 数据模型类
├── login_window.py      # 登录界面
├── main_window.py       # 主界面框架
├── book_manager.py      # 图书管理模块
├── borrow_manager.py    # 借阅管理模块
├── statistics.py        # 统计查询模块
├── utils.py             # 工具函数
├── requirements.txt     # 依赖清单
└── README.md            # 项目说明
```

## 数据库设计
- **users** 表：用户账号信息（用户名、密码、角色、姓名、学号、电话）
- **books** 表：图书信息（书名、作者、出版社、出版日期、ISBN、分类、库存）
- **borrow_records** 表：借阅记录（借阅人、图书、借阅日期、应还日期、归还日期、状态）
