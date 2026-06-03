# -*- coding: utf-8 -*-
# 数据模型类：定义系统核心数据结构

class User:
    # 用户信息数据类
    def __init__(self, user_id=None, username='', password='', role='user',
                 real_name='', student_id='', phone=''):
        self.id = user_id  # 用户ID（数据库自增）
        self.username = username  # 用户名（唯一）
        self.password = password  # 密码
        self.role = role  # 角色：admin管理员 / user普通用户
        self.real_name = real_name  # 真实姓名
        self.student_id = student_id  # 学号或工号
        self.phone = phone  # 联系电话

    @staticmethod
    def from_row(row):
        # 从数据库查询结果行创建User对象
        return User(row[0], row[1], row[2], row[3], row[4], row[5], row[6])


class Book:
    # 图书信息数据类
    def __init__(self, book_id=None, title='', author='', publisher='',
                 pub_date='', isbn='', category='', stock=0, total=0, cover_path=''):
        self.id = book_id  # 图书ID（数据库自增）
        self.title = title  # 书名
        self.author = author  # 作者
        self.publisher = publisher  # 出版社
        self.pub_date = pub_date  # 出版日期
        self.isbn = isbn  # ISBN编号（唯一）
        self.category = category  # 图书分类
        self.stock = stock  # 当前库存数量
        self.total = total  # 总数量
        self.cover_path = cover_path  # 封面图片路径（加分项）

    @staticmethod
    def from_row(row):
        # 从数据库查询结果行创建Book对象
        return Book(row[0], row[1], row[2], row[3], row[4], row[5],
                    row[6], row[7], row[8], row[9] if len(row) > 9 else '')


class BorrowRecord:
    # 借阅记录数据类
    def __init__(self, record_id=None, user_id=0, book_id=0,
                 borrow_date='', due_date='', return_date=None, status='borrowed',
                 book_title='', user_name=''):
        self.id = record_id  # 记录ID（数据库自增）
        self.user_id = user_id  # 借阅用户ID
        self.book_id = book_id  # 图书ID
        self.borrow_date = borrow_date  # 借阅日期
        self.due_date = due_date  # 应还日期
        self.return_date = return_date  # 归还日期（None表示未还）
        self.status = status  # 状态：borrowed借出 / returned已还 / overdue逾期
        self.book_title = book_title  # 书名（连表查询时填充）
        self.user_name = user_name  # 借阅人姓名（连表查询时填充）

    @staticmethod
    def from_row(row):
        # 从数据库查询结果行创建BorrowRecord对象
        r = BorrowRecord()
        r.id = row[0]  # 记录ID
        r.user_id = row[1]  # 用户ID
        r.book_id = row[2]  # 图书ID
        r.borrow_date = row[3]  # 借阅日期
        r.due_date = row[4]  # 应还日期
        r.return_date = row[5]  # 归还日期
        r.status = row[6]  # 借阅状态
        # 以下字段在连表查询时存在
        if len(row) > 7:
            r.book_title = row[7]  # 书名
        if len(row) > 8:
            r.user_name = row[8]  # 借阅人姓名
        return r
