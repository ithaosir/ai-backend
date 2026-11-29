class Student:
    def __init__(self, name, chinese, english):
        self.name = name
        self.chinese = chinese
        self.english = english

    def __str__(self):
        return f"姓名：{self.name} | 语文：{self.chinese} | 英语：{self.english}"


class Teacher:
    system_version = 1.0
    system_name = "教务处"

    def __init__(self):
        self.student_list = []

    def add(self):
        name = input("\n请输入姓名: ").strip()
        if not name:
            print("⚠️ 姓名不能为空！")
            return

        for s in self.student_list:
            if s.name == name:
                print(f"⚠️ 学生【{name}】已经存在！")
                return

        try:
            chinese = int(input("请输入语文成绩(0-100): "))
            if not (0 <= chinese <= 100):
                print("⚠️ 语文成绩必须在 0 到 100 之间！")
                return
        except ValueError:
            print("⚠️ 请输入有效的整数成绩！")
            return

        try:
            english = int(input("请输入英语成绩(0-100): "))
            if not (0 <= english <= 100):
                print("⚠️ 英语成绩必须在 0 到 100 之间！")
                return
        except ValueError:
            print("⚠️ 请输入有效的整数成绩！")
            return

        stu = Student(name, chinese, english)
        self.student_list.append(stu)
        print(f"✅ 成功添加学生：{name}")

    def show_all(self):
        if not self.student_list:
            print("\n📋 当前没有学生信息。")
            return
        print("\n--- 所有学生信息 ---")
        for s in self.student_list:
            print(s)
        print("----------------------\n")

    def run(self):
        print(f"🎓 欢迎来到{self.system_name} (版本: {self.system_version})")
        while True:
            print("\n##############")
            print("1. 添加学生")
            print("2. 查看所有学生")
            print("3. 退出系统")

            choice = input("请输入操作: ").strip()

            # 【关键修改】用 if-elif 替代 match-case，兼容所有 Python 3.x 版本
            if choice == "1":
                self.add()
            elif choice == "2":
                self.show_all()
            elif choice == "3":
                print("👋 感谢使用，再见！")
                break
            else:
                # 如果还是提示输入有误，说明输入的内容不是纯粹的 "1", "2", "3"
                print(f"⚠️ 输入有误！你实际输入的是: [{repr(choice)}]，请重新输入！")


if __name__ == "__main__":
    teacher = Teacher()
    teacher.run()
