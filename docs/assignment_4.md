# Assignment 4 教学：四子棋（Connect Four）

> **重要说明（先读）**：这一章教的是**思路**，不是替你写代码。作业规则明确写着"不允许加多余类、不允许加多余 public 方法"，所以下面的都是**流程和拆分**——你照着思路自己把 7 个文件一个一个写出来。

> **版主开场白**：Assignment 4 是"Unit 4 二维数组与动态数组"的期末大作业，但它的甜头在于——**这是你第一次写"能玩起来的东西"**。前面三题都是"输入→处理→输出"的管理系统，这一题是**回合制小游戏**：两人轮流落子、列满不换人、四子连成赢一局、统计积分、满盘平局。它能当"作业"考，也能当"项目"玩。拆解它的关键只有两个词：**"状态"和"规则"**。

---

## 〇、先读懂题目

### 1. 游戏规则（先玩两局再写代码）

* 棋盘：默认 **6 行 × 7 列**，也可以自定义（最小 **4 × 4**）；
* 两名玩家轮流落子：**O 先手，X 后手**（也可以自定义谁先，题目给了输入选项）；
* 每回合选一个**列号**，棋子会落进该列的**最下面还空着**的格子（像"叠叠乐"）；
* 如果选中的列**已经满了**：提示"该列已满"，**重新选列**（**不跳过回合**）；
* 某玩家在**横、竖、两条对角线**任一方向连成 **4 个**，立即赢下这一局；
* 棋盘**填满还没人赢** → 平局（这一局不计分）；
* **赢家得分 = 棋盘上剩余的空格数量**（所以"越早赢分越多"）；
* 默认玩 **1 局**，也可以多局；全部打完后**积分高者获胜**（同分平局）。

### 2. 文件与类的分工（UML 总览）

```text
ConnectFourMain ── 主程序（菜单、输入、调度）
Displayer       ── 负责所有"显示"（棋盘、得分、轮次）
ConnectFour     ── 游戏后端（棋盘、落子、判赢、积分）
 ├─ Disc        ── 一个棋子（O 或 X）
 └─ Player      ── 一个玩家（棋子类型 + 积分）
```

**双数组存储**（题目模板给的结构，必须遵守）：

```text
Disc[][] grid      → 棋盘：每个格子是"null（空）或一个 Disc 对象"
Player[] players   → 玩家：players[0] 是 O，players[1] 是 X（或按先手顺序）
```

> **版主心得**：**"空 = null"** 这个设计非常重要——数组开好就全是 null，落子时把 `grid[row][col] = new Disc(...)` 填进去。判断格子空不空、数剩余空格数、找每一列最低可落位置，都用 `== null` 判断。千万别用"0 表示空"混淆（因为 `0` 恰好是 O 棋子的类型值）。

### 3. 关键常量与方法清单

**ConnectFour.java 的常量**：

```java
public final static int DEFAULT_HEIGHT = 6;   // 默认行数
public final static int DEFAULT_WIDTH = 7;    // 默认列数
```

**Disc.java**：

```java
public final static int O_DISC = 0;
public final static int X_DISC = 1;
Disc(int discType);              // 构造
int GetDiscType();               // 取类型
```

**Player.java**：

```java
int GetDiscType();               // 这个玩家用 O 还是 X
int GetScore();                  // 当前积分
void AddScore(int points);       // 加分
```

**Displayer.java**（题目给 4 个显示方法）：

```java
void GameHeader();               // 游戏开场标题
void ScoreBoard(Player o, Player x);  // 显示两人得分
void ShowRound(int roundNum);    // 显示"第几局"
void ShowGrid(Disc[][] grid);    // 显示棋盘
```

**ConnectFour.java 的方法**（题目模板给定，**不许加多余的 public**）：

| 方法 | 作用 |
| :--- | :--- |
| `ConnectFour(int numRounds)` | 默认 6×7 |
| `ConnectFour(int numRounds, int height, int width)` | 自定义棋盘（≥4×4） |
| `GetCurrRound() / SetCurrRound(int)` | 当前第几局 |
| `GetNumRounds()` | 总共有几局 |
| `GetGrid() : Disc[][]` | 取棋盘 |
| `GetGridHeight() / GetGridWidth()` | 取行数/列数 |
| `ResetGrid()` | 清空棋盘（全部置 null） |
| `GetAllPlayers() : Player[]` | 取两个玩家 |
| `GetCurrPlayer() : Player` | 当前该谁下 |
| `SetCurrPlayer(int index)` | 指定当前玩家（0 或 1） |
| `IsGridFull()` | 棋盘是否满 |
| `Insert(int col) : int` | 落子，返回 `1` 成功 / `-1` 列已满 / `-2` 列号非法 |
| `NumAvailBlock() : int` | 剩余空格数量 |
| `GetCurrPlayerChar() : String` | 当前玩家的符号（"O" 或 "X"） |
| `SwitchPlayer()` | 切换玩家 |
| `HasRoundWinner() : boolean` | 本局是否已有赢家 |
| `GetGameWinner() : int` | 最终赢家：`0`/`1`，或 `-3`（平局） |

---

## 一、初始化：造一个"干净"的棋盘

```text
ConnectFour(numRounds, height, width):
  - 校验 height/width ≥ 4（题目要求），不满足就用默认或报错
  - 保存 numRounds、height、width
  - grid = new Disc[height][width]   （此时全是 null）
  - players = new Player[2]，players[0] = new Player(O_DISC)，players[1] = new Player(X_DISC)
  - currRound = 1
  - currPlayer = 0（先手 O，或由输入决定）
```

**`ResetGrid()` 的写法**（每局开始前调用）：

```text
for (int r = 0; r < height; r++)
    for (int c = 0; c < width; c++)
        grid[r][c] = null;
```

**注意**：`ResetGrid` 只清棋盘，**不清积分**——积分跨局累计。

> **版主心得**：写代码前先想清楚"每局开始时哪些东西要重置"：**棋盘要清零，玩家积分要保留，当前回合要重置**。想清楚这个"重置清单"，`ResetGrid` 和 `currRound` 才不会乱。

---

## 二、落子：`Insert(int col)` 的完整逻辑

这是整个作业最核心的方法，逻辑有 5 步：

```text
Insert(col):
  1. 列号合法吗？col < 0 或 col >= width → return -2
  2. 这一列满了吗？从最底行往上找
     - 如果 grid[0][col] != null（最上面那格都满了）→ return -1
  3. 从下往上找第一个空位：
     for (int r = height-1; r >= 0; r--)
         if (grid[r][col] == null) → 这里落子：grid[r][col] = new Disc(当前玩家类型)
  4. 落子成功 → return 1
```

**一步一步手推**（3 行的简化棋盘，O 先手，第 1 列连续落两次）：

```text
初始： [null,null,null]   ← 每列 3 格（行 0 顶、行 2 底）
落子(列1)：grid[2][1] = O   → 底格
落子(列1)：grid[1][1] = O   → 中间
落子(列1)：grid[0][1] = O   → 顶格
落子(列1)：grid[0][1] 非空 → 返回 -1（列已满）
落子(列9)：col >= width → 返回 -2（列号非法）
```

**"从下往上找"**：`for (r = height-1; r >= 0; r--)`，因为棋子往下掉，最下面的空位才是"落点"。

**为什么用 `new Disc(类型)` 而不是"整数"？** 题目要求棋盘装的是 `Disc` 对象（`Disc[][]`），空位是 `null`。这才是"二维对象数组"的标准用法——**对象数组的元素是引用，null 就是没放东西**。

**玩家符号怎么取？** `GetCurrPlayerChar()` 根据当前玩家类型返回 `"O"` 或 `"X"`——`Insert` 里用 `new Disc(currPlayer.GetDiscType())`。

---

## 三、判赢：从落点出发，检查四个方向

**这是最容易翻车的地方**。核心思路：**每落一子，只从这个落子点出发，检查四个方向有没有连成 4 个**（不用扫全盘——之前没赢，现在只可能因为这个新子才赢）。

### 1. 四个方向

用一个"方向表"描述往哪走：

| 方向 | 行偏移 | 列偏移 |
| :--- | :--- | :--- |
| 水平（左/右） | 0 | 1 |
| 竖直（上/下） | 1 | 0 |
| 主对角线（↘/↖） | 1 | 1 |
| 副对角线（↗/↙） | 1 | -1 |

### 2. 检查一个方向的算法

以落子点 `(r, c)` 为基准，沿某个方向数"同色连续棋子"：

```text
count = 1（落子自己算一个）
向一个方向走（dr, dc）：一直走，只要没越界、格子非空、且和落子同色（同 Disc 类型），count++；
向反方向走（-dr, -dc）：同样累加；
最后 if (count >= 4) → 这一局赢了
```

**手推示例**（水平方向连 4）：

```text
棋盘某行： . . O O O O .
          落子在第 4 个 O（下标），向左数到 3 个、向右数到 0 个
          count = 4 → 赢
```

**边界检查必写**：`r + dr` 不能出 `[0, height-1]`，`c + dc` 不能出 `[0, width-1]`——否则数组越界。

> **版主心得**：**"从落点出发"是缩小问题规模的关键**。如果你每次都用"扫全盘找 4 连"，代码又长又容易错；而"只检查变化点"只要 4 个方向 × 最多 3 步 = 12 次判断。这个思想（只看增量）在算法里叫"**增量检测**"，Assignment 3 的"按 ID 找书"也是类似的意思。

### 3. `HasRoundWinner()` 怎么用

每落一子后调用 `HasRoundWinner()` 判断这一子有没有赢。**谁赢的？** 就是刚刚落子的那个人（当前玩家），因为之前没人赢。

---

## 四、回合流程与计分

### 1. 一局内部（`ConnectFourMain` 的 `play one round` 逻辑）

```text
RoundStart:
  ResetGrid()
  打印 "第 N 局开始"（ShowRound）
  打印得分板（ScoreBoard）

循环（直到 HasRoundWinner() 或 IsGridFull()）:
  显示轮到谁
  显示棋盘（ShowGrid）
  读列号（循环直到合法：列号数字）
  调 Insert(col)
    - 返回 -1（列满）→ 提示，重选（不换人）
    - 返回 -2（列号非法）→ 提示，重选（不换人）
    - 返回 1 → 落子成功
  判断 HasRoundWinner() → 有赢家 → 结束本局
  否则判断 IsGridFull() → 满了 → 平局 → 结束本局
  否则 SwitchPlayer()（换人）

结算:
  赢家积分 += 棋盘上剩余空格数（NumAvailBlock()）
  平局：不加分
```

### 2. 得分线为什么是"剩余空格数"？

题目规定赢家得分 = 落子后棋盘剩余的空格数。

* 棋盘的"已占用格数" = 落子总数；
* 剩余空格 = `高度 × 宽度 - 已占用格数`。

**`NumAvailBlock()`** 实现：数 `grid` 里值为 `null` 的格子数。

**手推**：6×7 = 42 格。假如某局在第 21 子时赢了——剩余 21 格，赢家得 21 分。

**注意**：赢家的得分要在"赢棋那一刻"算，因为棋盘之后不再变化（本局立即结束）。

### 3. 多局结束后的总胜负

```text
全部 numRounds 局打完后：
  比较 players[0].GetScore() 与 players[1].GetScore()
  相等 → GetGameWinner() 返回 -3（平局）
  players[0] 高 → 返回 0
  players[1] 高 → 返回 1
```

**`GetGameWinner()` 的返回码**：`0` / `1` / `-3`。前端拿这个值打印"最终赢家：O"或"平局"。

---

## 五、`Displayer` 的显示设计

`Displayer` 是**纯显示类**，所有输出都归它管（前后端分离）。四个方法：

### 1. `GameHeader()`

打印游戏标题，比如"四子棋 Connect Four"。

### 2. `ScoreBoard(Player o, Player x)`

打印：

```text
O 玩家：12 分
X 玩家：9 分
```

### 3. `ShowRound(int roundNum)`

打印"第 N 局开始"。

### 4. `ShowGrid(Disc[][] grid)`

**最麻烦的一个**：
* 用 `'O'` 显示 O 棋子、`'X'` 显示 X 棋子；
* **`null` 显示成空格**（不能打印 "null"！）；
* 行末加换行，列之间加分隔（如 `|`）。

伪代码：

```text
for (r = 0; r < height; r++) {
    打印每一行的分隔线（可选）
    for (c = 0; c < width; c++) {
        if (grid[r][c] == null) 打印 " . "
        else if (类型 == O) 打印 " O "
        else 打印 " X "
    }
    换行
}
打印底部列号（1 2 3 ... 7）
```

**棋盘显示的小细节**：行号从上往下**从上到下显示**——但内容上网格 `grid[0]` 是**顶行**。你写入时从"行 height-1（底）"开始填，显示时从 `r=0`（顶）开始打印，正好对应画面。

> **版主心得**：`ShowGrid` 传什么？**传 `Disc[][] grid`**（题目签名如此），所以你需要 `cf.GetGrid()` 拿棋盘传进去。或者把 Displayer 的方法设计成接收 `ConnectFour` 对象——但**题目模板定了签名，别乱改**。用 `GetGrid()` 传。

---

## 六、`ConnectFourMain` 的结构

```text
main:
  创建 ConnectFour 对象（默认 1 局、6×7；或让用户输入局数/尺寸）
  创建 Displayer 对象
  打印 GameHeader
  循环 currRound = 1..numRounds:
      ShowRound(currRound)
      ScoreBoard(players)
      开始本局（见第四节流程）
      SetCurrRound(currRound+1)
  全部结束：
      按 GetGameWinner() 打印最终结果
```

**输入校验**（题目要求）：
* 局数输入：至少 1；
* 自定义尺寸：高、宽都要 ≥4；
* 起始玩家输入：只能是 'O' 或 'X'；
* 每次选列：必须是 1..width 的整数（由 Insert 返回 -2 兜底）。

---

## 七、开发顺序（按这个顺序写，少走弯路）

1. **写 Disc**：一个字段 + 构造 + getter，10 行；
2. **写 Player**：三个方法，15 行；
3. **写 ConnectFour 的"骨架"**：字段、构造、ResetGrid、getter/setter——先用 3×3 小棋盘测试；
4. **写 Insert**：核心方法，用小棋盘手推验证（先测"列满"和"列号非法"两个返回码）；
5. **写 NumAvailBlock / IsGridFull**：都是数 null，5 分钟；
6. **写判赢**：**先用 4 个方向的手推数据测**（比如手动摆一个水平 4 连，验证 `HasRoundWinner` 返回 true）——这一步最容易错，别等主程序写完才测；
7. **写 SwitchPlayer / GetCurrPlayerChar / GetCurrRound**；
8. **写 Displayer 的 4 个方法**（先用简单格式，跑通再美化）；
9. **写 ConnectFourMain**：把流程串起来；
10. 补注释、检查常量/辅助方法、检查"没加多余类"。

**测试技巧**：临时在 main 里写两行直接玩一局（不经过完整菜单），验证落子→判赢→得分链条。

---

## 八、常见错误清单

| 错误 | 后果 | 怎么改 |
| :--- | :--- | :--- |
| 显示 null 时打印 "null" | 棋盘显示难看 | `null` 显示为空格或 `"."` |
| 落子从顶行往下找 | 棋子"浮"在顶上 | 从 `height-1` 往上找空位 |
| 列满时 `SwitchPlayer()` | 错误地换了回合 | 列满/列号非法时**不换人**，重新输入 |
| 判赢扫全盘 | 代码长、慢 | 只从落点出发检查 4 个方向 |
| 判赢边界检查漏了 | 数组越界崩溃 | 每走一步都检查 `0 <= r+dr < height` |
| 对角方向偏移符号写错 | 对角线检测失效 | 主对角线 (1,1)、副对角线 (1,-1) |
| 用 `0` 表示空格 | 和 O 棋子（类型 0）混淆 | 空格必须用 `null` |
| 得分在下一局才加 | 分数错位 | 赢棋瞬间加 `NumAvailBlock()` |
| 自定义尺寸没校验 ≥4 | 题目要求不满足 | 输入时校验 |
| 加了多余的 public 方法 | 违反作业规则 | 辅助方法用 private |

---

## 九、交卷前自我检查

* [ ] 7 个文件齐全（ConnectFour / Disc / Player / Displayer / ConnectFourMain + 题目给的模板）；
* [ ] 没有多余的类和 public 方法；
* [ ] 棋盘 `Disc[][]`，空格是 `null`；
* [ ] 用的是普通二维数组（没有 `ArrayList`/`LinkedList`）；
* [ ] 列满警告且**不跳过回合**；
* [ ] 四个方向判赢正常、边界检查完整；
* [ ] 赢家得分 = 剩余空格数，正确计算；
* [ ] 满盘平局处理正确（不加分、EndRound）；
* [ ] 起始玩家可选 O/X，输入校验；
* [ ] 注释写了（Communication 分）。

---

> **版主心得**：Assignment 4 的难点其实不在"代码量"（682 行 benchmark 说明它确实不小），而在**判赢+回合流转的细节**：列满不换人、平局不算分、得分=剩余空格。**先把这四条写进伪代码，再动手敲 Java**——伪代码对了，编码就是翻译。最后打两局完整游戏、翻一下成绩，你会有"写完了一个能玩的东西"的成就感——这正是编程最好玩的地方。

---
