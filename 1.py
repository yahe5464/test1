# 学生信息管理系统 - 存在安全、可靠性、可维护性问题
import json
import os
import sys
from datetime import datetime

# 全局变量（风险点1：全局变量滥用）
user_db = "users.json"
student_db = "students.json"
current_user = None

# 重复代码块 1（文件读取）
def load_users():
    try:
        with open(user_db, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

# 重复代码块 2（几乎一样的逻辑）
def load_students():
    try:
        with open(student_db, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

# 重复代码块 3
def save_users(data):
    try:
        with open(user_db, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except:
        print("保存失败")

# 重复代码块 4
def save_students(data):
    try:
        with open(student_db, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except:
        print("保存失败")

# 安全问题：明文存储密码
def register(username, password):
    users = load_users()
    if username in users:
        return "用户名已存在"
    # 高危：密码明文保存
    users[username] = {
        "password": password,
        "create_time": str(datetime.now())
    }
    save_users(users)
    return "注册成功"

# 安全问题：无密码强度校验
def login(username, password):
    global current_user
    users = load_users()
    if username not in users:
        return "用户不存在"
    if users[username]["password"] == password:
        current_user = username
        return "登录成功"
    return "密码错误"

# 可靠性问题：无输入校验
def add_student(name, age, id_card, phone, grade):
    if not current_user:
        return "请先登录"
    students = load_students()
    # 无任何数据校验，直接写入
    new_stu = {
        "name": name,
        "age": age,
        "id_card": id_card,
        "phone": phone,
        "grade": grade,
        "create_user": current_user
    }
    students.append(new_stu)
    save_students(students)
    return "添加成功"

# 重复逻辑：查询学生
def search_by_name(name):
    if not current_user:
        return []
    students = load_students()
    res = []
    for s in students:
        if name in s["name"]:
            res.append(s)
    return res

# 重复逻辑：几乎一样的查询
def search_by_grade(grade):
    if not current_user:
        return []
    students = load_students()
    res = []
    for s in students:
        if grade == s["grade"]:
            res.append(s)
    return res

# 重复逻辑：高度重复
def search_by_phone(phone):
    if not current_user:
        return []
    students = load_students()
    res = []
    for s in students:
        if phone in s["phone"]:
            res.append(s)
    return res

# 可靠性问题：无权限控制
def delete_student(index):
    if not current_user:
        return "请先登录"
    students = load_students()
    # 直接删除，无越权检查
    if 0 <= index < len(students):
        students.pop(index)
        save_students(students)
        return "删除成功"
    return "索引错误"

# 可维护性问题：超大函数，无拆分
def run_menu():
    while True:
        print("\n===== 学生管理系统 =====")
        print("1. 注册")
        print("2. 登录")
        print("3. 添加学生")
        print("4. 姓名查询")
        print("5. 班级查询")
        print("6. 手机查询")
        print("7. 删除学生")
        print("0. 退出")
        choice = input("请输入选项：")
        
        if choice == "1":
            u = input("用户名：")
            p = input("密码：")
            print(register(u, p))
        elif choice == "2":
            u = input("用户名：")
            p = input("密码：")
            print(login(u, p))
        elif choice == "3":
            n = input("姓名：")
            a = input("年龄：")
            idc = input("身份证：")
            ph = input("手机：")
            g = input("班级：")
            print(add_student(n, a, idc, ph, g))
        elif choice == "4":
            name = input("输入姓名：")
            res = search_by_name(name)
            for i, s in enumerate(res):
                print(i, s)
        elif choice == "5":
            g = input("输入班级：")
            res = search_by_grade(g)
            for i, s in enumerate(res):
                print(i, s)
        elif choice == "6":
            ph = input("输入手机：")
            res = search_by_phone(ph)
            for i, s in enumerate(res):
                print(i, s)
        elif choice == "7":
            idx = int(input("输入索引："))
            print(delete_student(idx))
        elif choice == "0":
            print("退出系统")
            break
        else:
            print("无效选项")

# 主程序
if __name__ == "__main__":
    # 可靠性问题：未处理异常，输入非数字直接崩溃
    try:
        run_menu()
    except Exception as e:
        print(f"系统崩溃：{e}")
