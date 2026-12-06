# Assignment 3：Library System 制作思路

> **版主前言**：Assignment 3 是这个学期最难的一个大作业——但它难的不是"写代码"，而是**设计**。
>
> 老规矩：**先自己完成**，遇到问题再看思路；**不提供完整代码**，只做思路分析；**思路可以复制，但是代码不行**。
>
> 这个作业是 Unit 3 的总复习：继承、多态、封装、抽象类，一个都跑不掉。

---

## 〇、先读懂题目

课件里的 Assignment 3 是一个**图书管理系统**，核心功能：

1. **导入书目**：从 `BookList.txt` 里读取所有书；
2. **手动加书**：输入书类型、书名、页数、额外信息；
3. **显示所有书目** / **按类型显示书目**；
4. **借书** / **还书**：借书要输入书 ID、借书人、借阅天数，按规则算出到期日。

### 三类书，三种"额外信息"

题目里最关键的设定是——**书分三种，每种多一个"额外信息"**：

| 书类型 | 常量 | 额外信息（Extra Info） | 借阅年限规则（看课件） |
| :--- | :--- | :--- | :--- |
| 历史书 History | `HISTORY = 0` | 是不是 BCE（公元前） | 见课件 |
| 非小说 NonFiction | `NON_FICTION = 1` | 题材（Sports/Science...） | 见课件 |
| 小说 Novel | `NOVEL = 2` | 等级 level（1–3） | 见课件 |

> **版主心得**：看一眼这个表就该反应过来——**"三种书共享大部分、只差一个字段"**，这就是**继承**的教科书场景。题目只给了常量，**规则细节以课件原文为准**，版主不在这里替你算死，但设计思路下面讲清楚。

### 数据文件格式：BookList.txt

```text
[书类型]:[书名]:[页数]:[额外信息]
```

例子：

```text
0:History of CIMP:100:false
1:Basketball and Kevin Wong:200:Sports
2:The Great Gatsby:300:3
0:Guns, Germs, and Steels:700:true
```

**设计题眼**：读到 `0` 就 `new History(...)`、读到 `1` 就 `new NonFiction(...)`、读到 `2` 就 `new Novel(...)`——**同样的"存数组"，数组里却是三种不同的对象**。这叫**多态**。

---

## 一、类结构：先画 UML 再写代码

题目已经给了类的骨架，版主帮你理清楚"谁继承谁"：

```text
Book（抽象类）
├── History      （多一个 boolean isBCE）
├── NonFiction   （多一个 String genre）
└── Novel        （多一个 int level）
```

**`Book` 里放"所有书都有的东西"**：

* 字段：`bookId`、`title`、`numPages`、`borrower`、`dueDate`、`isBorrowed`
* 功能：`GetTitle()`、`GetNumPages()`、`SetBorrower()`、`GetBorrower()`、`GetBookId()`、`GetDueDate()`、`SetDueDate()`、`IsBorrowed()`
* **抽象方法**：`Borrow(String borrower, int numDays)`（三种书的借阅规则不同）和 `ExtraInfo()`（三种书额外信息不同）

**`History` / `NonFiction` / `Novel` 各干两件事**：

1. 构造函数：先 `super(bookId, title, numPages)`，再存自己的额外字段；
2. 实现那两个抽象方法：`Borrow()` 按各自规则写、`ExtraInfo()` 返回自己的字符串。

**`LibrarySys` 做业务**：`ImportBooks(filename)`、`AddBook(type, title, pages, extraInfo)`、`DisplayAllBooks()`、`BorrowBook(...)`、`ReturnBook(...)`。

> **版主心得**：UML 图别只画框框——**把 `Borrow` 和 `ExtraInfo` 标成斜体（抽象方法）**，把继承箭头从 `Book` 指向三个子类画出来，这是 Unit 3 的作业，评分里明确要求。

---

## 二、`Book` 抽象类怎么定

| 成员 | 类型 | 说明 |
| :--- | :--- | :--- |
| `bookId` / `title` / `numPages` | private 字段 | 所有书共有 |
| `borrower` / `dueDate` / `isBorrowed` | private 字段 | 借阅状态，所有书共有 |
| 常量 `HISTORY / NON_FICTION / NOVEL` | `public final static int` | 书类型 |
| `Borrow(String, int)` | **abstract** | 各子类规则不同 |
| `ExtraInfo()` | **abstract** | 各子类返回自己的额外信息 |
| 各类 getter/setter | public | 按课件要求写 |

**边界很清晰**：`Book` 自己**不知道**"BCE 是什么"、"genre 怎么存"——那是子类的事。`Book` 只负责"书都有什么"。这就是**父类定义共性、子类定义个性**。

> **避坑**：`isBCE`、`genre`、`level` **一律放子类**，不要塞进 `Book` 再加个 `null`——放父类要么浪费字段、要么失去类型安全。**抽象类的意义就是让你不必写"所有可能用到的字段"**。

---

## 三、三个子类的借阅逻辑

`Borrow(String borrower, int numDays)` 每类书的规则不同，**以课件描述为准**。设计思路上，每个子类都是这个模式：

1. 判断 `numDays` 是否**符合本类的借阅年限规则**——不符合返回 `-4`；
2. 判断这本书是不是**已经被借走**了——是则返回 `-5`；
3. 都通过 → 记录借书人、计算到期日（`SetDueDate`）、返回 `1`。

**到期日怎么算？** 本质是"今天的日期 + 借阅天数"——Java 里用 `java.util.Date` 和 `Calendar`（或 `Date` 的毫秒计算）。**别自己手算年月日**，用库类最稳（L22 附近的"日期处理"课件有讲过）。

`ExtraInfo()` 就三行：

```java
// History:   return isBCE ? "Yes" : "No";      （按课件要求）
// NonFiction: return genre;
// Novel:      return String.valueOf(level);
```

**界面上的 `Extra Info` 列**：显示所有书时，`Extra Info` 那一列的**表头会随书类型变**（比如 History 显示 "Is BCE"）——这就是**多态在界面层的体现**：同一个方法 `ExtraInfo()`，三种书给出三种答案。

---

## 四、`LibrarySys`：业务层怎么组织

### 1. `ImportBooks(filename)`

步骤和 Assignment 2 的"读文件"一模一样：

1. 打开文件、逐行读（`FileReader + BufferedReader`）；
2. 每行按 `:` 拆开（`split`），拿到 `类型`、`书名`、`页数`、`额外信息`；
3. **按类型 `switch`** → `new History` / `new NonFiction` / `new Novel`；
4. 调 `bookDb.AddBook(...)` 存起来，**计数 +1**；
5. 返回"加了几本书"，失败返回 `0`。

> **版主心得**：拆分字符串时，**页数要 `Integer.parseInt`、BCE 要 `Boolean.parseBoolean`、level 也要转 int**——字符串转基本类型，L01.2 讲过，这里正好实战。

### 2. `AddBook(type, title, pages, extraInfo)`

手动加书。返回码：`1` 成功、`0` 书类型非法、`-1` 页数非法、`-2` 额外信息非法。

**思路**：先验 `type` 是不是 0/1/2，再验 `pages` 是不是正数，再验 `extraInfo` 格式对不对（比如 Novel 的 level 是不是数字），**全部通过才 `new` 对象**。注意：`LibrarySys` 调 `bookDb.AddBook(Book)`，而**书 ID 是 `BookDatabase` 自动生成的**（`GenNewBookId()`），你不用管。

### 3. `DisplayAllBooks()` / `DisplayAllBooks(int bookType)`

显示的表头固定：`Book ID`、`Book Type`、`Book Name`、`Total Pages`、`Extra Info`。

* 显示全部：遍历所有书，每本用 `GetTitle()` 等 getter 打印；
* 按类型显示：遍历时**只打印 `type` 等于参数的那一种**。

**注意**：`Extra Info` 列的值来自 `book.GetExtraInfo()`——**不管当前书是哪种类型，调的是同一个方法名**。这就是多态。

### 4. `BorrowBook(bookId, borrower, numDays)`

返回码：`1` 成功、`-3` 书 ID 不存在、`-4` 借阅天数违反规则、`-5` 已被借走。

**思路**：

1. 用 `bookDb.GetBookAt(...)`/按 ID 找书（找不到 → `-3`）；
2. 调这本书自己的 `Borrow(...)`——**借阅规则由书自己判断**，你只管把返回值往上抛；
3. 把 `Borrow` 的返回码直接返回（`1`/`-4`/`-5` 语义完全一致）。

**这就是多态最爽的地方**：`LibrarySys` 不需要知道"这本是 Novel 还是 History"，`borrow` 调下去，书自己知道规则。

### 5. `ReturnBook(bookId)`

返回码：`1` 成功、`-3` 找不到书、`-6` 这本书根本没被借过。

**思路**：找到书 → `isBorrowed` 为 false → 返回 `-6`；否则 `Return()`（清空借书人、置未借出）、返回 `1`。

---

## 五、界面层：`LibraryMain`

课件已经给了 `LibraryMain` 的骨架：

```java
LibrarySys libSys = new LibrarySys();
String bookListFilename = "BookList.txt";
```

**界面层只做三件事**：读输入、调 `libSys`、按返回码打印。菜单就是"显示几个选项 → 读一个数字 → switch 分发"。

> **避坑**：
>
> * 日期显示用 `Date` 的格式化（`SimpleDateFormat` 或 `String.format`），**别打印一长串毫秒**；
> * 菜单输入用 `nextInt()` 之后要吃掉换行符，再读字符串；
> * 所有 `-3/-4/-5/-6` 都要有对应提示——**返回码不翻译，等于没做错误处理**。

---

## 六、作业要求里容易被忽略的分

1. **不能改 `BookDatabase.java`**——它提供 `AddBook`、`GetBookAt`、`NumBooks`、`DeleteBook` 等，**它就是你的"数据层"**，和 Assignment 2 的 `Database` 一个角色。
2. **不能新增 public 方法**（除课件列出之外），但可以写 **private helper**——建议至少两个：
   * 一个"返回码翻译器"（`private String codeMessage(int code)`）；
   * 一个"日期计算器"（`private Date calcDueDate(...)`）。
3. **常量至少 5 个**：书类型常量已经在 `Book` 里了，再数数界面菜单、数组上限、日期格式这些地方。
4. **必须用继承、封装、多态**：`Book` 家族就是继承+多态，`private` 字段 + getter/setter 就是封装——**别写成"三个类各自独立"**。
5. **4 个显示方法放在界面层**，其余全部在业务层和模型层。
6. **日期用 `java.util.Date`**，作业明确允许。

---

## 七、测试顺序（别乱来）

1. 先测 `ImportBooks`——控制台打印读到的书数，和 `BookList.txt` 行数对一下；
2. 再测 `DisplayAllBooks()`——看 `Extra Info` 列**三种书是不是都显示对了**；
3. 再测"按类型显示"——只出该类型的书；
4. 再测借书：正常借、借已被借走的书（`-5`）、天数不合规（`-4`）、不存在的 ID（`-3`）；
5. 再测还书：正常还（`1`）、还没借过的书（`-6`）、不存在的 ID（`-3`）；
6. 最后测 `AddBook` 的三种非法输入（`0`/`-1`/`-2`）。

---

## 最后说两句

Assignment 3 的难点不在"某一行代码"，而在**整体结构**——`Book` 家族负责"书本身"，`LibrarySys` 负责"业务"，`LibraryMain` 负责"对话"，`BookDatabase` 负责"存"。

一旦你发现"这里要在 `LibrarySys` 里写 `if (book instanceof Novel)`"——**停一下**，那是信号：该用多态了。让方法去问对象"你是谁、你怎么办"，而不是主流程自己 `instanceof` 判断。**这就是 Unit 3 这门课想让你领会的东西**。
