# Assignment 2 教学：学生登录系统

> **重要说明（先读）**：这一章教的是**怎么做这道作业**，不是替你写代码。作业规则明确写着"不允许提供完整方案"，所以我给你的是**分解好的思路、返回码设计、开发顺序和避坑清单**。你照着思路自己写，代码一行一行敲出来，思路可以抄，代码不行。

> **版主开场白**：Assignment 2 是"Unit 2 三件套"（08 方法、09 类与对象、10 银行系统）的综合大考——它同时考**类设计**（StuSys/StuSysMain 分工）、**方法设计**（值传递、返回码）、**数组操作**（增删改查）、**输入校验**（5 位密码、范围判断）。题目给的 `Database.java` 是"存钱的地方"，你的 `StuSys` 是"柜台的业务员"——这套"前端/后端"分工是真实软件开发的样子。跟紧思路，一步一步来。

---

## 〇、先读懂题目

### 1. 系统在做什么？

一个**学生信息管理系统**，流程是：

```text
启动 → 加载 AcctInfo.txt 数据 → 显示登录界面
        │
        ├─ 用户名/密码正确 → 进入学生菜单
        │      ├─ 1. 查看个人信息
        │      ├─ 2. 添加课程
        │      ├─ 3. 删除课程
        │      ├─ 4. 修改课程成绩
        │      ├─ 5. 修改密码
        │      └─ 6. 退出登录 → 回到登录界面
        │
        └─ 错误 → 提示错误信息，回到登录界面
```

**关键设计点**：登录成功后**不是直接退出程序**，而是回到**登录界面**，等待下一个学生登录。整个系统是"一个登录循环里套一个菜单循环"。

### 2. 两个类的分工（UML）

```text
StuSysMain                       StuSys
────────────                     ──────────────────────────
+ main(String[])                  - Database db
                                  - String loginAcctId
                                  - int currNewId
                                  + ImportAcct(String filename)
                                  + CreateNewAcct(String, String, String) : int
                                  + Login(String, String) : int
                                  + Logout()
                                  + GetStudentName(String) : String
                                  + NumCourse(String) : int
                                  + GetCourseNameAt(String, int) : String
                                  + GetCourseGradeAt(String, int) : int
                                  + GetGPA(String) : int
                                  + AddCourse(String, String) : boolean
                                  + DropCourse(String, int) : int
                                  + EditCourse(String, int, int) : int
                                  + ChangePassword(String, String, String, String) : int
```

**分工原则**：

* **StuSys（后端）**：只做"业务逻辑"和"数据读写"，**不碰 `Scanner`，不打印菜单**；
* **StuSysMain（前端）**：只做"和用户打交道"——`Scanner` 输入、打印菜单和结果、把错误码翻译成人话。

> **版主心得**：题目要求"前后端分离"就是这个意思：StuSys 里不出现一句 `System.out.println` 的菜单提示。这不仅是作业要求，也是**所有真实程序**的架构习惯——业务代码可以复用到网页、App，UI 层随便换。

### 3. 数据文件 AcctInfo.txt 的格式

```text
[ID]:[NAME]:[PASSWORDS]:[COURSE1_NAME]:[COURSE1_GRADE]:[COURSE2_NAME]:[COURSE2_GRADE]:...
```

例如：

```text
00000:Kevin Wong:00000
10001:Sunny Wong:11111:MHF4U:75:ENG4U:71:AMU4M:83:MDM4U:-100
```

**规则**：

* 每个学生一行；ID 从 10000 开始、递增分配；
* 密码**正好 5 位、纯数字**（无符号、无字母）；
* 成绩范围 0–100；特殊值：`-100` 表示**正在修（TBD）**，`-200` 表示**已退课（DROPPED）**；
* 一个学生可以有很多课程，也可以**一门都没有**。

### 4. 题目限制（扣分点，逐条对照看）

1. **不允许改 `Database.java`**（但可以调用它的方法）；
2. 不允许加多余的类、不允许加 `StuSys` 之外的 `public` 方法；
3. 必须**分文件**：`StuSys.java`、`StuSysMain.java`、`Database.java` 在同一个文件夹；
4. 必须**前后端分离**：StuSys 不输出菜单；
5. 至少 **5 个常量**；至少 **2 个辅助方法**（每个辅助方法超过 1 行才算有效）；
6. 必须做**足够的输入校验**：密码 5 位数字、两次密码一致、菜单选项合法、成绩 0–100、课程存在。

---

## 一、需求拆解：每个功能用哪些方法？

先别写代码，先想清楚"用户点一个功能，后端需要哪些方法拼起来"：

| 菜单功能 | 前端要做的事 | 后端用到的方法 |
| :--- | :--- | :--- |
| 查看个人信息 | 打印姓名 + 所有课程 + 成绩 + GPA | `GetStudentName` + `NumCourse` + `GetCourseNameAt` + `GetCourseGradeAt` + `GetGPA` |
| 添加课程 | 输入课程名 → 看结果 | `AddCourse` |
| 删除课程 | 先列出课程 → 输入序号 → 看结果 | `NumCourse` + `GetCourseNameAt` + `DropCourse` |
| 修改成绩 | 先列出课程 → 输入序号 + 新成绩 | `GetCourseNameAt` + `EditCourse` |
| 修改密码 | 输旧密码、新密码、再输一次 | `ChangePassword` |
| 登录 / 退出 | 登录界面输入、退出回登录界面 | `Login` / `Logout` |

**返回码统一约定**（`int` 方法）：

| 返回码 | 含义 |
| :--- | :--- |
| `1` | 成功 |
| `-1` | 学生不存在（或空 ID） |
| `-2` | 密码错误 |
| `-3` | 两次输入的密码不一致（或新密码与旧密码相同） |
| `-4` | 账户数已满（100 个上限） |
| `-5` | 课程序号越界 |
| `-6` | 成绩不合法（不在 0–100） |
| `-7` | 密码格式不合法（不是 5 位数字） |
| `-8` | 没有已完成的课程（无法算 GPA） |

> **版主心得**：**返回码 = 前端和后端的"暗号"**。后端返回 `-2`，前端就知道"要提示密码错误"。统一约定用 `1`/负数，前端用 `switch` 翻译。这个习惯在 Assignment 3、4 里继续通用。

---

## 二、数据结构设计

### 1. 为什么用"二维数组 + 常量"

`Database` 内部用二维数组存所有学生：每一行是一个学生，第一列 ID、第二列姓名、第三列密码、第四列起是课程名/成绩交替。

你自己在 `StuSys` 里需要知道这些"列号"的含义，但**不能直接写 `row[0]` 这种魔法数字**——用常量：

```java
public final static int ARRAY_ID_POS = 0;
public final static int ARRAY_NAME_POS = 1;
public final static int ARRAY_PASS_POS = 2;
public final static int ARRAY_START_OF_COURSE_POS = 3;
public final static int ARRAY_COURSE_NAME_POS = 0;
public final static int ARRAY_COURSE_GRADE_POS = 1;
public final static int DEFAULT_NUM_ACCOUNT = 100;
```

这样一来，读代码的人（和判卷老师）一眼就懂 "`row[ARRAY_NAME_POS]` 是姓名"，而不是靠猜。

### 2. StuSys 里放什么

```text
private Database db;          // 数据仓库，所有增删改查都通过它
private String loginAcctId;   // 当前登录的是哪个学生（null 表示未登录）
private int currNewId;        // 下一个要分配的 ID（从 10000 开始）
```

### 3. 一开始就要实现的方法

题目给了框架：`ImportAcct(String filename)` 已经写好大半——它读文件、调 `Database.ImportAcct` 按行导入。你只需要理解它，不用动。

> **版主心得**：作业里"给了代码的地方"要读懂，但**能不动就不动**。动得越多，越容易踩坑。

---

## 三、登录流程的设计细节

### 1. `GetStudentName(String id)`

* 先判断 `id` 是否为空，空返回 `null`；
* 调 `db.IsAcctExist(id)` 判断学生存在不存在；
* 存在则返回 `db.GetAcctName(id)`。

**为什么单独设计这个方法？** 前端登录前要显示"欢迎 XX"，而这个检查也用于登录时的第一步校验——复用。

### 2. `Login(String id, String pass)`

**校验的顺序很重要**：

1. 先判断学生是否存在（调 `GetStudentName`，不存在返回 `-1`）；
2. 再看密码是否匹配（调 `db.GetAcctPass(id)`，不对返回 `-2`）；
3. 都通过：**把当前 ID 记到 `loginAcctId` 里**，返回 `1`。

**为什么先查学生再查密码？** 因为"密码错"和"用户不存在"要提示不同的信息——顺序反过来就区分不了。

**为什么登录后要记住 `loginAcctId`？** 因为后面的操作（改密码、加课）都不需要用户再输入 ID——同一会话里默认"就是这个人"。**这是"会话状态"的雏形**。

### 3. `Logout()`

把 `loginAcctId` 设回 `null`，前端回到登录界面。

> **版主心得**：这类"会话"设计是真实系统的核心概念（登录态、token）。作业里只用了一个字段，但理解它，你就理解了"为什么服务器知道你现在是谁"。

---

## 四、逐功能的思路

### 功能 1：查看个人信息

前端拿三样东西：姓名、课程列表、GPA。

* 姓名：`GetStudentName(loginAcctId)`；
* 课程：`NumCourse` 拿课程数，循环 `GetCourseNameAt` / `GetCourseGradeAt` 拿每门课；
* GPA：`GetGPA`。

**`NumCourse` 的逻辑**：遍历这个学生那一行的课程区（从 `ARRAY_START_OF_COURSE_POS` 开始，每次跳 2 个），**遇到空字符串或 null 就停**，返回已数的数量。

**`GetGPA` 的逻辑**：

* 遍历所有课程，**只统计成绩 ≥ 0 的**（即"已完成"的课程）；
* 求平均，取整（用 `int` 除法或 `(int)` 强转）；
* 如果**一门完成的课都没有**（比如全是 -100），返回 `-8`。

**边界**：如果学生一门课都没有，`NumCourse` 返回 0，前端显示"暂无课程"。

### 功能 2：添加课程（`AddCourse(id, courseName)`）

1. 校验 `id` 非空且存在，不存在返回 `-1`；
2. 课程名不能是空字符串；
3. **判重**：如果已有同名课程，不添加（返回什么？题目没规定——自己定，但**必须不让它重复添加**）；
4. 找到该学生行的**第一个空位**（课程名位置为空字符串），调 `db.AddCourse(id, courseName)`；
5. 成功返回 `1`。

**易错**：课程区是"名-成绩"成对存放的，添加课程时**成绩要一起初始化**为 `-100`（正在修），不能只写课程名把后面挤乱。

### 功能 3：删除课程（`DropCourse(id, pos)`）

1. 校验 `id`、`pos`（大于等于 0 且小于课程数），越界返回 `-5`；
2. 调 `db.DropCourse` 删除；
3. 返回 `1` / `-1`。

**注意**：`pos` 是"第几门课"（0 开始），**不是**数组下标——课程区每门课占 2 个位置（名+成绩），所以真正的数组下标是 `ARRAY_START_OF_COURSE_POS + pos * 2`。这个换算最容易错。

### 功能 4：修改成绩（`EditCourse(id, pos, grade)`）

1. 校验 `id`、`pos`（越界返回 `-5`）；
2. 校验 `grade` 在 **0–100**（不在返回 `-6`）；
3. 调 `db.UpdateCourseGradeAt`；
4. 返回 `1`。

**注意**：允许把成绩改成 `-100` 吗？题目说"成绩必须是 0–100"，所以 **-100/-200 这些特殊值不属于"修改"的合法输入**——改成绩只接受 0–100。

### 功能 5：修改密码（`ChangePassword(id, oldPass, newPass, retypePass)`）

1. 校验 `id` 存在（`-1`）；
2. 校验旧密码正确（`-2`）；
3. 校验新密码格式：**5 位、纯数字**（`-7`）；
4. 校验两次新密码一致（`-3`）；
5. 调 `db.UpdateAcctPass`；
6. 返回 `1`。

**顺序**：先验证"旧密码对不对"，再验证"新密码格式"，最后验证"两次一致"。**顺序反了，返回码就乱了**——比如两次密码不一致但旧密码也错时，应该先报哪个？按上面的顺序报。

### 功能 6：注册（`CreateNewAcct`）

1. 检查是否已满 `DEFAULT_NUM_ACCOUNT`（`-4`）；
2. 密码 5 位数字校验（`-7`）；
3. 两次密码一致（`-3`）；
4. 调 `db.AddAcct`（内部用 `currNewId` 分配新 ID，成功后 `currNewId++`）；
5. 返回 `1`。

**注意**：`currNewId` 必须在 `ImportAcct` 之后才确定——题目框架里 `currNewId += db.ImportAcct(filename, currNewId);` 这行就是在保证"下一个新 ID 接着现有的最大 ID 往后排"。

---

## 五、StuSysMain 的结构

主程序只做三件事：**输入、调度、打印**。

```text
main 开始
├─ 创建 StuSys 对象，调 ImportAcct("AcctInfo.txt") 加载数据
├─ 登录循环（while true）
│   ├─ 打印登录界面
│   ├─ 读用户名、密码
│   ├─ 调 Login
│   │    ├─ 失败 → 打印对应错误 → 继续循环
│   │    └─ 成功 → 进入功能菜单循环
│   │        ├─ 打印菜单、读选项
│   │        ├─ switch 分发到对应功能
│   │        ├─ 各功能读参数、调后端、翻译返回码打印
│   │        └─ 退出登录（Logout）→ 回到外层循环
│   └─ 注册选项（输入用户名密码两次）
└─ while 结束
```

**返回码翻译**：写一个辅助方法 `PrintError(int code)`（或者直接在 switch 里打印），把 `-1` 翻成"用户不存在"，`-2` 翻成"密码错误"……

**辅助方法计数**：题目要求 ≥2 个辅助方法，建议：

1. `PrintError(int code)` —— 返回码翻译；
2. `IsValidPassword(String pass)` —— 5 位数字校验（前端也用）。

> **版主心得**：主程序越"薄"越好。主程序里如果出现了"课程区下标换算"这种逻辑，说明你写错地方了——那是后端的事。

---

## 六、开发顺序（照着做就不会乱）

1. **读框架**：先把 `Database.java` 的每个方法签名和返回类型过一遍（`GetAcctPass`、`AddCourse`、`UpdateCourseGradeAt`……）；
2. **写 StuSys 的字段 + 常量 + `ImportAcct` 骨架**（题目已给，确认能编译）；
3. **写"读"的方法**：`GetStudentName`、`NumCourse`、`GetCourseNameAt`、`GetCourseGradeAt`、`GetGPA`——这些不修改数据，最好调试；
4. **写"登录/注册"**：`Login`、`Logout`、`CreateNewAcct`；
5. **写"写"的方法**：`AddCourse`、`DropCourse`、`EditCourse`、`ChangePassword`；
6. **最后写 `StuSysMain`**：菜单、循环、返回码翻译——此时后端都测过了，主程序只做"接线"。

**每写完一个方法，就在 main 里写三行测试调一下**（用临时 `System.out.println`），别等全部写完再测。**一次只引入一个 bug** 是调试的黄金原则。

---

## 七、常见坑清单

| 坑 | 后果 | 怎么避 |
| :--- | :--- | :--- |
| 课程序号 `pos` 和数组下标混用 | 越界或改错课程 | 数组下标 = `ARRAY_START_OF_COURSE_POS + pos * 2` |
| GPA 把 -100（正在修）也算进平均 | GPA 偏低 | 只统计成绩 ≥ 0 的课 |
| 登录后不记 `loginAcctId` | 后续操作不知道该操作谁 | 登录成功立即赋值 |
| 删除课程时只删课程名不删成绩 | 课程区错位 | 成对删除 |
| 改密码不校验 5 位数字 | 密码格式变脏 | 前后端都要校验 |
| 添加课程不判重 | 同一门课重复 | 先遍历判重 |
| 返回码和返回类型不匹配 | 编译不过 | `int` 方法统一返回 1/负数；`boolean` 只用于"成功/失败" |
| 在 StuSys 里 `System.out.println` 菜单 | 扣"前后端分离"分 | 业务代码不打印 UI |

---

## 八、交卷前的自我检查清单

* [ ] `StuSys.java`、`StuSysMain.java`、`Database.java` 三个文件在同一文件夹，能编译；
* [ ] `Database.java` **没有改过**；
* [ ] 没有新增 `public` 方法（辅助方法用 `private`）；
* [ ] 常量 ≥5 个、辅助方法 ≥2 个（每个 >1 行）；
* [ ] 缺课程名/密码 5 位/成绩范围/菜单选项都有校验；
* [ ] 注释写了（作业里注释有分）；
* [ ] 没用到课程范围外的 Java 新特性（比如 `ArrayList`——题目要求用数组）。

---

> **版主心得**：这道题的核心不是"写完所有功能"，而是**把"前后端分离 + 返回码 + 校验"三件事做干净**。功能代码谁都会写，但"校验全、返回码清楚、主程序薄"才是能拿 A 的写法。开始写之前，先把本章第二节的表格和第三节的流程在纸上画一遍——**纸上画清楚，电脑上就少 debug 两小时**。

---
