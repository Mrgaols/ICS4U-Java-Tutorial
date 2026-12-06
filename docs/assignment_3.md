# Assignment 3 教学：图书借阅系统

> **重要说明（先读）**：这一章教的是**思路**，不是替你写代码。作业规则明确写着"不允许改 `BookDatabase.java`、不允许加多余类"，所以下面的所有代码都是**伪代码级别的示意**——你要照着思路自己写出来。

> **版主开场白**：Assignment 3 是"Unit 3 三件套"（14 继承、15 封装、16 重载重写、17 多态）的综合大考。它比 Assignment 2 多了一样东西：**抽象类**。题目明说"Book 必须是抽象类"——因为你有一类书（历史、非虚构、小说），它们借书的天数规则各不相同，只能由子类各自实现。这一章教你**怎么把"一个抽象的 Book 概念"拆成"三个具体的书"**，再让系统统一借还。

---

## 〇、先读懂题目

### 1. 系统在做什么？

```text
启动 → ImportBooks("BookList.txt") 导入书单
        │
        └─ 主循环（LibraryMain）：
             ├─ 1. 显示全部图书
             ├─ 2. 按类型显示图书（0 历史 / 1 非虚构 / 2 小说）
             ├─ 3. 借书（输入书号、借阅人、天数）
             ├─ 4. 还书（输入书号）
             ├─ 5. 添加图书（类型、书名、页数、额外信息）
             └─ 6. 退出
```

### 2. 类的结构（UML）

```text
                 Book (abstract)
                 ──────────────────────────
                 # HISTORY = 0
                 # NON_FICTION = 1
                 # NOVEL = 2
                 ──────────────────────────
                 - bookId : int
                 - title : String
                 - numPages : int
                 - borrower : String
                 - dueDate : Date
                 ──────────────────────────
                 + IsBorrowed() : boolean
                 + GetTitle() : String
                 + GetNumPages() : int
                 + GetBookId() : int
                 + GetBorrower() : String
                 + SetBorrower(String) : void
                 + Return() : void
                 + GetDueDate() : Date
                 + SetDueDate(Date) : void
                 + <<abstract>> Borrow(String borrower, int numDays) : boolean
                 + <<abstract>> ExtraInfo() : String
                        ▲
        ┌───────────────┼───────────────┐
     History        NonFiction        Novel
   - isBCE : bool  - genre : String  - level : int
```

**三个子类的构造参数**：

* `History(bookId, title, numPages, boolean isBCE)` —— 历史书要标"是不是公元前（BCE）"；
* `NonFiction(bookId, title, numPages, String genre)` —— 非虚构书有"体裁"（如 Sports、Business）；
* `Novel(bookId, title, numPages, int level)` —— 小说有"难度等级"（数字）。

### 3. 书单文件 BookList.txt 的格式

```text
[类型]:[书名]:[页数]:[额外信息]
```

例如：

```text
0:History of CIMP:100:false
1:Basketball and Kevin Wong:200:Sports
2:The Great Gatsby:300:3
2:Harry Potter, The ICS Prince:400:1
1:Why Michael Jordan is the best:500:Sports
0:Roman Empire:775:true
```

**解析要点**：

* 第 1 段类型：`0`/`1`/`2`；
* 第 4 段是**类型相关**的：历史是 `true/false`，非虚构是体裁字符串，小说是数字。
* 课程要求"读到不合法的行就跳过"是加分项，不强求。

### 4. 借书规则（子类的 `Borrow` 方法）

| 书类型 | 借阅天数上限 | 说明 |
| :--- | :--- | :--- |
| 历史（BCE = true） | ≤ 14 天 | 公元前的历史书 |
| 历史（BCE = false） | ≤ 7 天 | 普通历史书 |
| 非虚构（页数 < 500） | ≤ 15 天 | 薄的非虚构 |
| 非虚构（页数 ≥ 500） | ≤ 25 天 | 厚的非虚构 |
| 小说 | 按公式（见课件 PDF） | 小说借期由等级和页数决定 |

**`Borrow(borrower, numDays)` 的返回**：借成功返回 `true` 并**设置借阅人和到期日**；天数超出上限返回 `false`。

> **版主心得**：注意 `Borrow` 是**抽象方法**——父类不知道每类书的规则，所以只在父类"签字"，规则全交给子类实现。这就是抽象类存在的意义：**父类定"必须有一件事叫借书"，子类决定"怎么借"**。

### 5. 题目限制（逐条对照）

1. 不允许改 `BookDatabase.java`（但可以调用它的方法）；
2. 必须分文件（`Book.java`、`History.java`、`NonFiction.java`、`Novel.java`、`LibrarySys.java`、`LibraryMain.java`、`BookDatabase.java`）；
3. 不能加多余的类 / `public` 方法（辅助方法用 `private`，且**超过 1 行才算有效**）；
4. 必须**有效利用**继承、封装、多态（这就是为什么 `Book` 必须抽象）；
5. 至少 5 个常量、2 个辅助方法；
6. 前后端分离：**除了题目给的 4 个显示方法**，其他后端方法不能打印；
7. 日期用 `java.util.Date`。

---

## 一、需求拆解：`LibrarySys` 的方法与返回码

| 功能 | 后端方法 | 返回码 |
| :--- | :--- | :--- |
| 导入书单 | `ImportBooks(String filename) : int` | 返回成功导入的数量 |
| 加一本书 | `AddBook(int bookType, String title, int numPages, String extraInfo) : int` | `1` 成功；`0` 类型不合法；`-1` 页数不合法；`-2` 额外信息不合法 |
| 显示全部 | `DisplayAllBooks() : void` | — |
| 按类型显示 | `DisplayAllBooks(int bookType) : void` | — |
| 借书 | `BorrowBook(int bookId, String borrower, int numDays) : int` | `1` 成功；`-3` 书不存在；`-4` 天数超限；`-5` 已被借走 |
| 还书 | `ReturnBook(int bookId) : int` | `1` 成功；`-3` 书不存在；`-6` 从未借过 |

**为什么 `AddBook` 的返回码是 `0/-1/-2` 而不是 `-1/-2/-3`？** 因为题目模板就是这么定的（`0` 表示"失败"而不是"成功"）——**以题目给定为准，不要自作主张改**。

**`LibrarySys` 的字段**：

```text
private BookDatabase bookDb;    // 所有书都存这里
```

**`LibraryMain` 的框架**（题目已给）：

```text
LibrarySys libSys = new LibrarySys();
String bookListFilename = "BookList.txt";
// 然后 libSys.ImportBooks(bookListFilename);
```

---

## 二、BookDatabase 的角色

**`BookDatabase` 是"仓库"，它自己不关心书是什么类型**——它只认 `Book` 引用（多态的经典用法）。

它提供的方法（你只需要调用，不要改）：

| 方法 | 作用 |
| :--- | :--- |
| `GenNewBookId()` | 分配下一个书号 |
| `AddBook(String filename)` | 从文件导入所有书（返回导入数量） |
| `AddBook(Book newBook)` | 加一本 `Book` 对象（返回 `1` 成功 / `0` 失败） |
| `NumBooks()` | 总共有几本书 |
| `DeleteBook(int pos)` | 删除第 pos 本 |
| `GetBookAt(int pos)` | 取第 pos 本（返回 `Book`） |

**为什么说"它只认 Book"？** 因为 `History`、`NonFiction`、`Novel` 都是 `Book` 的子类（`History extends Book`），所以都能装进 `Book[]`。**你往 `AddBook(Book)` 里传任何子类对象都可以**——这就是**多态**。

**`AddBook(String filename)` 的解析逻辑（题目已实现）**：

```text
逐行读文件 → 按 ":" 拆成 4 段
→ 按第 1 段的类型 new 对应子类（History/NonFiction/Novel）
→ 调 AddBook(Book) 存进去
```

**你的 `ImportBooks` 只需要**：

```text
return bookDb.AddBook(filename);
```

这就是把 ImportBooks 的活"转包"给 BookDatabase。所以 `ImportBooks` 一行就能写完——但题目要你"有效利用"，所以别嫌它短，**职责划分清楚**就是加分点。

> **版主心得**：判卷老师会看你"有没有把导入逻辑复制一份"——如果你自己再写一遍解析，既重复又容易跟 `BookDatabase` 的行为不一致。**能复用就复用**。

---

## 三、Book 抽象类的设计

为什么 `Book` 必须抽象？因为：

1. **没有"一般意义上的书"**——每本书一定属于某种类型，书号规则、借期规则都取决于类型；
2. 题目要求"Borrow 和 ExtraInfo 由子类实现"——这两个方法在父类里没有通用实现。

### 1. 父类里放什么（所有书共享的）

```text
字段：bookId, title, numPages, borrower, dueDate   （全部 private，封装）
构造：Book(int bookId, String title, int numPages)   （初始化前三个）
方法：IsBorrowed()          → 判断 borrower 是否为 null
      GetTitle/GetNumPages/GetBookId/GetBorrower/SetBorrower
      Return()             → 借阅人清空、到期日清空
      GetDueDate/SetDueDate
抽象方法：Borrow(String, int) : boolean
          ExtraInfo() : String
常量：HISTORY=0, NON_FICTION=1, NOVEL=2
```

### 2. 子类里放什么

```text
History:    private boolean isBCE;       构造 ...(id,title,pages,isBCE)
            Borrow: BCE 时 ≤14 天，否则 ≤7 天
            ExtraInfo: 返回 "true"/"false"（BCE 标记）
NonFiction: private String genre;        构造 ...(id,title,pages,genre)
            Borrow: 页数 <500 → ≤15 天，否则 ≤25 天
            ExtraInfo: 返回 genre
Novel:      private int level;           构造 ...(id,title,pages,level)
            Borrow: 按公式算上限
            ExtraInfo: 返回 level（数字字符串）
```

### 3. 构造方法的写法（一定要 `super`）

```java
public History(int bookId, String title, int numPages, boolean isBCE) {
    super(bookId, title, numPages);   // 先初始化父类字段
    this.isBCE = isBCE;
}
```

**`super(...)` 必须放在第一行**——L14 的铁律。

### 4. `Borrow` 的标准流程（每个子类都要做）

```text
Borrow(borrower, numDays):
  1. 判断 numDays 是否超过本类上限（超出 → return false）
  2. SetBorrower(borrower)
  3. SetDueDate(今天 + numDays 天)
  4. return true
```

**注意**：`Borrow` **不负责判断"这本书是不是已被借走"**——那是 `LibrarySys.BorrowBook` 的职责（返回 `-5`）。子类的 `Borrow` 只管"天数规则"和"登记借阅人"。**职责分离要清楚**。

> **版主心得**：数一数 `Borrow` 里"算今天+numDays"这段，三个子类都会用到——可以放进父类的一个 **protected 辅助方法**里（比如 `protected Date CalcDueDate(int days)`），但题目要求"辅助方法 ≥2 个"，你还可以再写一个比如 `protected boolean IsWithinDays(int days, int maxDays)`。**复用能显著减少重复代码，也是"有效利用继承"的加分点。**

---

## 四、显示方法的思路

`DisplayAllBooks()` 显示全部书；`DisplayAllBooks(int bookType)` 只显示某类书。

**表头设计**：题目要求"按类型显示时，Extra Info 列的标题要跟着类型变"：

| 显示方式 | 表头 |
| :--- | :--- |
| 全部 | `ID | Title | Pages | Type | Extra Info | Borrower | Due Date` |
| 历史 | Extra Info 列标题变成 `Is BCE` |
| 非虚构 | 保持 `Extra Info`（或 `Genre`） |
| 小说 | 保持 `Extra Info`（或 `Level`） |

**怎么在遍历时判断类型并格式化？** 两种思路：

1. **多态**（推荐）：遍历 `bookDb.GetBookAt(i)`，调 `book.ExtraInfo()` 拿额外信息，调 `book.GetTitle()` 等；
2. **instanceof 分支**：判断类型后用不同表头。

**"全部显示"那行**还要显示类型名（`History`/`NonFiction`/`Novel`）——可以用 `instanceof` 判断，也可以加一个 `GetTypeName()`（但题目没给，自己加 `public` 方法可能被扣分，**用 `instanceof` 更安全**）。

**输出格式**：用 `String.format` 或 `System.out.printf` 对齐（L03 的宽度控制），比如：

```text
%-6s %-30s %-8s %-12s %-12s %-12s %s
```

---

## 五、借书与还书的校验顺序

### 借书 `BorrowBook(bookId, borrower, numDays)`

**从上到下依次校验，遇到哪个返回哪个**：

1. 按 `bookId` 找到书（遍历 0..NumBooks-1，取 `GetBookAt(i).GetBookId()` 比较）——找不到返回 `-3`；
2. 判断这本书是否已被借走（`IsBorrowed()`）——已借返回 `-5`；
3. 判断天数是否超过规则（调 `book.Borrow(borrower, numDays)`，返回 `false` 就是天数超限）——返回 `-4`；
4. 全部通过 → 返回 `1`。

**注意 3 和 4 的顺序**：`Borrow` 方法内部已经处理了"设置借阅人+到期日"，所以你的 `BorrowBook` 里**只判断返回值**；不要自己再设置一遍。

### 还书 `ReturnBook(bookId)`

1. 找到书（找不到 → `-3`）；
2. 判断是否借过（`!IsBorrowed()` → `-6`，注意 `-6` 表示"从未借过"，不是"已经还了"）；
3. 调 `book.Return()` 清空借阅人和到期日；
4. 返回 `1`。

**易错**：`Return()` 是父类 `Book` 的方法，借阅人、到期日的清空逻辑写在父类里，三个子类共用——**这就是继承的好处**。

---

## 六、LibraryMain 的结构

```text
main:
  创建 LibrarySys
  importbooks("BookList.txt") 并打印导入数量
  while (true):
    打印菜单（1 显示全部 / 2 按类型 / 3 借书 / 4 还书 / 5 添加 / 6 退出）
    读选项
    switch:
      1 → DisplayAllBooks()
      2 → 读类型(0/1/2) → DisplayAllBooks(type)
      3 → 读书号、借阅人、天数 → BorrowBook → 按返回码打印
      4 → 读书号 → ReturnBook → 按返回码打印
      5 → 读类型、书名、页数、额外信息 → AddBook → 按返回码打印
      6 → 退出循环
      其他 → 提示无效选项，重新显示菜单
```

**返回码翻译**（前端要做的事）：

| 返回码 | 打印什么 |
| :--- | :--- |
| `1` | 操作成功 |
| `0` | 类型不合法（添加时） |
| `-1` | 页数不合法（添加时） |
| `-2` | 额外信息不合法（添加时） |
| `-3` | 找不到这本书 |
| `-4` | 借阅天数超出上限 |
| `-5` | 这本书已被借出 |
| `-6` | 这本书从未被借出（无需归还） |

**把翻译逻辑抽成辅助方法** `PrintError(int code)`，别在 switch 里写一长串。

> **版主心得**：`LibraryMain` 里要处理"添加图书时额外信息的格式"——历史书输入 `true/false`，非虚构输入体裁，小说输入数字。**用 switch 按类型分支**，并在输入不合法时传 `-2` 上来说明。别把解析逻辑写进 `AddBook`——那是前端的活，`AddBook` 只做"校验 + 存"。

---

## 七、开发顺序

1. **理清 `BookDatabase`**：读它的方法签名和常量，确认它怎么存书（`Book[]`）；
2. **写 `Book` 抽象类**：字段 + 构造 + 普通方法 + 两个抽象方法。**先编译通过**；
3. **写三个子类**：构造（记得 `super`）+ `Borrow` 规则 + `ExtraInfo`。**注意 History 的 BCE 分支**；
4. **写 `LibrarySys` 的导入 + 显示**：`ImportBooks`（一行转包）、`DisplayAllBooks`（先用 4 个固定方法，别急着格式化美观）；
5. **写借还**：`BorrowBook`、`ReturnBook`——校验顺序别乱；
6. **写 `AddBook`**：校验类型/页数/额外信息 + 交给 `bookDb.AddBook(newBook)`；
7. **最后写 `LibraryMain`**：菜单、输入、返回码翻译；
8. **补注释、检查常量/辅助方法数量**。

**每写完一个子类，用 main 里两行测试一下**：`Book b = new History(1, "Test", 100, true); System.out.println(b.ExtraInfo());`——确认多态的"父类引用调子类方法"能跑通。

---

## 八、常见错误清单

| 错误 | 后果 | 怎么改 |
| :--- | :--- | :--- |
| `Book` 忘了写 `abstract` | 不符合题目"必须抽象"要求 | 加上 `abstract class Book` |
| 子类构造忘写 `super(...)` | 编译错误 | 第一行 `super(bookId, title, numPages)` |
| `Borrow` 里自己判"已借走" | 重复逻辑、返回码乱 | 已借判断放 `BorrowBook`，`Borrow` 只管天数+登记 |
| `ExtraInfo` 返回了数字而非字符串 | 编译错误 | 用 `String.valueOf(level)` |
| 历史书 BCE 分支写反 | 借期规则全错 | BCE=true → ≤14；false → ≤7 |
| 非虚构页数条件写成 ≤500 | 边界错 | 题目是"< 500 用 15 天"，≥500 用 25 天 |
| 按类型显示时表头没变 | 扣分 | 表头随类型切换（尤其 Is BCE） |
| 日期用了 `java.sql.Date` | 可能编译过但语义不对 | 用 `java.util.Date` |
| 辅助方法只有 1 行 | 不计入"≥2 辅助方法"要求 | 每个辅助方法都要有实际逻辑 |

---

## 九、交卷前自我检查

* [ ] `BookDatabase.java` 一字未改；
* [ ] `Book` 是 `abstract`，`Borrow`/`ExtraInfo` 是抽象方法；
* [ ] 三个子类都实现了抽象方法；
* [ ] 所有字段 `private`，通过 getter/setter 访问；
* [ ] 常量 ≥5、辅助方法 ≥2（每个 >1 行）；
* [ ] 显示方法与业务方法分离（后端不打印）；
* [ ] 日期用 `java.util.Date`；
* [ ] 返回码严格按题目（尤其 `AddBook` 的 `0/-1/-2`）；
* [ ] 注释写了（Communication 分）。

---

> **版主心得**：Assignment 3 的"送分点"其实不在代码量，而在**结构**：Book 抽象 + 三个子类 + BookDatabase 多态容器 + 返回码清晰的 LibrarySys。开始写之前，先把 UML（本页第〇节第 2 点）在纸上画出来，标好每个类的字段和方法——**图一画，思路就通了**。写代码的时候盯着图写，写出来就是"结构"而不是"一锅粥"。

---
