---
layout: default
title: "Day 2: コレクションフレームワークの効果的な活用"
---
# Day 2: コレクションフレームワークの効果的な活用

## 学習の目的と背景

あるサービスに、次の順番で会員がアクセスしました。

```
user003, user001, user003, user002
```

この記録を使って、3つのことを頼まれました。

| 依頼 | ほしい結果 |
|---|---|
| A. 来た順に、全部残したい | `user003, user001, user003, user002` |
| B. 来た人を、1人1回ずつ知りたい | `user001, user002, user003`（順番は問わない） |
| C. 人ごとに、何回来たかを知りたい | `user001` は1回、`user002` は1回、`user003` は2回 |

**先に考える**：`ArrayList` だけを使って、3つとも作るとします。B と C では、1件足すたびに、どんな処理を自分で書く必要がありますか。手元のメモに1〜2文で書いてください。

<details markdown="1">
<summary>書いたら開く</summary>

B では、足す前に「もう入っていないか」を、リストの中から探す処理が要ります。C では、その人の回数をどこかに持っておき、探して1増やす処理が要ります。

Java には、B のように重複を入れない **Set** と、C のように「人」から「回数」を引ける **Map** が、はじめから用意されています。入れ物を選ぶだけで、探す処理を自分で書かなくて済みます。

</details>

今日は、`ArrayList` の復習から始めて、Set と Map、そのほかのコレクション（データをまとめて入れておく入れ物）を使います。終わったときに、「重複してよいか」「順番は要るか」「何を手がかりに探すか」から、入れ物を自分で選べるようになるのが目標です。

## 前提知識と準備

### 必要な前提知識
- Javaの基本構文（変数、制御構文、クラスなど）
- オブジェクト指向プログラミングの基本概念
- ArrayListの基本的な使い方

### 環境準備
- Eclipse（Pleiades All in One。入れ方は[環境構築](../phase0/setup.md)を参照）
- Java 21（Pleiades に入っている JDK 21）

### プロジェクト作成手順

始める前に、[Gitによる資産管理](../phase0/git.md)の「毎日の提出の流れ」の 1. のとおり、提出用のリポジトリ（Phase0 で clone した `training` フォルダ）に、今日の作業用のブランチ（`day02`）を作っておきます。

1. Eclipseを起動します。
2. メニューの「ファイル」→「新規」→「Java プロジェクト」を選択します。
3. プロジェクト名を「JavaCollections_Day2」と入力します。
4. **「デフォルト・ロケーションの使用」のチェックを外し、「ロケーション」に `C:\work\training\JavaCollections_Day2` と入力します**（Macは `/Users/（自分のユーザー名）/work/training/JavaCollections_Day2`）。
5. 「JRE」の欄で「実行環境 JRE の使用」を選び、「JavaSE-21」を選択します。
6. `module-info.java` を作るチェックがあれば、外します。
7. 「完了」をクリックしてプロジェクトを作成します。

> 画面はPleiades（日本語化したEclipse）の表記です。英語版のEclipseでは「File」→「New」→「Java Project」、「Finish」のように英語で表示されます。

## 基本概念の解説

### 1. コレクションフレームワークの概要

Javaのコレクションフレームワークは、データの集合を格納し操作するためのクラスとインターフェースの集まりです。主に以下の3つのカテゴリに分類されます：

1. **List**：順序付けられた要素のコレクション。重複を許可します。
   - 例：ArrayList, LinkedList, Vector

2. **Set**：重複を許可しない要素のコレクション。
   - 例：HashSet, LinkedHashSet, TreeSet

3. **Map**：キーと値のペアを格納するコレクション。キーは重複できません。
   - 例：HashMap, LinkedHashMap, TreeMap

**用語解説: コレクションフレームワーク**  
データの集合を扱うためのクラスとインターフェースの枠組みです。Java 1.2から導入され、データ構造の実装と操作を標準化しています。コレクションフレームワークを使用することで、効率的なデータ操作が可能になります。

### 2. Listインターフェースとその実装

#### ArrayList

`ArrayList`は、配列をベースにした`List`インターフェースの実装です。ランダムアクセス（インデックスによる要素へのアクセス）が高速ですが、要素の挿入や削除は比較的遅いという特徴があります。

```java
// ArrayListの基本的な使い方
List<String> names = new ArrayList<>();
names.add("山田");  // 要素の追加
names.add("佐藤");
names.add("鈴木");
System.out.println(names.get(1));  // インデックスによる要素の取得（結果: 佐藤）
names.remove(0);  // インデックスによる要素の削除
names.contains("鈴木");  // 要素の存在確認（結果: true）
```

#### LinkedList

`LinkedList`は、双方向リンクリストをベースにした`List`インターフェースの実装です。先頭と末尾の追加や削除は高速ですが、ランダムアクセスは比較的遅いという特徴があります。中間の挿入や削除は、前後のつなぎ替えだけならO(1)ですが、その場所まで要素を順にたどる時間（O(n)）もかかります。`add(1, "田中")`のように位置を番号で指定しても、番号からその要素へ直接は移れないため、たどる処理は省けません（O(1)やO(n)の意味は、このあとの「HashSet」で説明します）。

```java
// LinkedListの基本的な使い方
List<String> names = new LinkedList<>();
names.add("山田");
names.add("佐藤");
names.add("鈴木");
names.add(1, "田中");  // 指定位置への要素の挿入（その位置まで順にたどってから挿入する）
```

### 3. Setインターフェースとその実装

#### HashSet

`HashSet`は、ハッシュテーブルをベースにした`Set`インターフェースの実装です。要素の追加、削除、検索が高速（平均的にO(1)の時間計算量）ですが、要素の順序は保証されません。

**用語解説: オーダー記法（Big O表記）**  
アルゴリズムの実行時間や必要なスペースが入力サイズによってどのように変化するかを表す記法です。例えば、O(1)は定数時間、O(n)は入力サイズに比例する時間、O(log n)は対数時間を意味します。

```java
// HashSetの基本的な使い方
Set<String> uniqueNames = new HashSet<>();
uniqueNames.add("山田");  // 要素の追加
uniqueNames.add("佐藤");
uniqueNames.add("山田");  // 重複する要素は追加されない
System.out.println(uniqueNames.size());  // 結果: 2
```

#### LinkedHashSet

`LinkedHashSet`は、`HashSet`と同様にハッシュテーブルをベースにしていますが、要素の挿入順序を保持するという特徴があります。

```java
// LinkedHashSetの基本的な使い方
Set<String> orderedUniqueNames = new LinkedHashSet<>();
orderedUniqueNames.add("山田");
orderedUniqueNames.add("佐藤");
orderedUniqueNames.add("鈴木");
// 要素は追加された順序で取得される
```

#### TreeSet

`TreeSet`は、赤黒木をベースにした`Set`インターフェースの実装です。要素は自然順序（natural ordering）または指定されたComparatorによってソートされます。

```java
// TreeSetの基本的な使い方
Set<String> sortedUniqueNames = new TreeSet<>();
sortedUniqueNames.add("山田");
sortedUniqueNames.add("佐藤");
sortedUniqueNames.add("鈴木");
// 要素はアルファベット順（または指定された順序）で取得される
```

### 4. Mapインターフェースとその実装

#### HashMap

`HashMap`は、ハッシュテーブルをベースにした`Map`インターフェースの実装です。キーと値のペアを格納し、キーによる値の検索が高速（平均的にO(1)の時間計算量）ですが、キーの順序は保証されません。

```java
// HashMapの基本的な使い方
Map<String, Integer> ages = new HashMap<>();
ages.put("山田", 30);  // キーと値のペアを追加
ages.put("佐藤", 25);
ages.put("鈴木", 40);
System.out.println(ages.get("佐藤"));  // キーによる値の取得（結果: 25）
ages.remove("山田");  // キーによるペアの削除
```

#### LinkedHashMap

`LinkedHashMap`は、`HashMap`と同様にハッシュテーブルをベースにしていますが、キーの挿入順序または最近アクセスした順序（アクセス順序）を保持するという特徴があります。

```java
// LinkedHashMapの基本的な使い方
Map<String, Integer> orderedAges = new LinkedHashMap<>();
orderedAges.put("山田", 30);
orderedAges.put("佐藤", 25);
orderedAges.put("鈴木", 40);
// キーと値のペアは追加された順序で取得される
```

#### TreeMap

`TreeMap`は、赤黒木をベースにした`Map`インターフェースの実装です。キーは自然順序または指定されたComparatorによってソートされます。

```java
// TreeMapの基本的な使い方
Map<String, Integer> sortedAges = new TreeMap<>();
sortedAges.put("山田", 30);
sortedAges.put("佐藤", 25);
sortedAges.put("鈴木", 40);
// キーと値のペアはキーのアルファベット順（または指定された順序）で取得される
```

### 5. コレクションの選択基準

コレクションを選択する際は、以下の点を考慮することが重要です：

1. **データの特性**：
   - 順序が重要か？
   - 重複を許可するか？
   - キーと値のペアが必要か？

2. **操作の種類と頻度**：
   - 検索が多いか？
   - 挿入/削除が多いか？
   - ランダムアクセスが必要か？

3. **パフォーマンス要件**：
   - 時間計算量（Big O）
   - 空間計算量（メモリ使用量）

#### 主なコレクションの計算量比較

| コレクション | 追加 | 削除 | 検索 | 特徴 |
|------------|------|------|------|------|
| ArrayList | O(1)（注1） | O(n) | O(1)（注2） | ランダムアクセスが速い |
| LinkedList | O(1)（注1） | O(1)（注3） | O(n) | 先頭・末尾の追加/削除が速い |
| HashSet | O(1) | O(1) | O(1) | 重複なし、順序なし |
| LinkedHashSet | O(1) | O(1) | O(1) | 重複なし、挿入順序あり |
| TreeSet | O(log n) | O(log n) | O(log n) | 重複なし、ソート済み |
| HashMap | O(1) | O(1) | O(1) | キー重複なし、順序なし |
| LinkedHashMap | O(1) | O(1) | O(1) | キー重複なし、挿入順序あり |
| TreeMap | O(log n) | O(log n) | O(log n) | キー重複なし、ソート済み |

- 注1：末尾への追加の場合。途中への挿入はO(n)（ArrayListは後ろの要素をずらす時間、LinkedListは位置までたどる時間）。
- 注2：インデックスによるアクセスの場合。値による検索はO(n)。
- 注3：先頭・末尾の削除や、Iterator（要素を順にたどる部品）でたどり着いた要素をその場で削除する場合。中間の位置の番号や、値を指定して削除する場合は、そこまでたどるためO(n)。

#### 取り出す順番の違い：登録順と優先順

要素を先頭から1つずつ取り出して処理する入れ物を、**キュー**（`Queue`インターフェース）と呼びます。`poll()`で、先頭の要素を取り出して、キューから取り除きます。どの要素が先頭になるかは、実装で違います。

- **登録順**：`LinkedList`をキューとして使い、`offer()`で末尾に追加すると、先に入れたものから出てきます。30、10、20の順に入れると、30、10、20の順に出ます。
- **優先順**：`PriorityQueue`は、入れた順に関係なく、比較した順でいちばん前になる要素から出てきます。同じ3つなら、10、20、30の順に出ます。比較の順は、`TreeSet`と同じく、自然順序か、指定したComparatorで決まります。

`PriorityQueue`は、比較して同じ順位になる要素も、重複として除かずに全部持ちます。ただし、同じ順位の要素どうしがどの順で出てくるかは保証されず、入れた順になるとは限りません。また、比較した順に出てくるのは`poll()`で取り出すときで、for文でたどったときの順番は保証されません。

### 6. hashCode()とequals()の重要性

`HashSet`や`HashMap`などのハッシュベースのコレクションでは、`hashCode()`と`equals()`メソッドが正しく実装されていることが重要です。

**用語解説: hashCode()とequals()**  
`hashCode()`はオブジェクトのハッシュコード（整数値）を返すメソッドで、`equals()`は2つのオブジェクトが等しいかどうかを判定するメソッドです。ハッシュベースのコレクションでは、これらのメソッドを使用して要素の格納位置の決定や等価性の判定を行います。

```java
// hashCode()とequals()の実装例
public class Person {
    private String name;
    private int age;
    
    // コンストラクタ、ゲッター、セッターは省略
    
    @Override
    public boolean equals(Object obj) {
        if (this == obj) return true;
        if (obj == null || getClass() != obj.getClass()) return false;
        Person person = (Person) obj;
        return age == person.age && Objects.equals(name, person.name);
    }
    
    @Override
    public int hashCode() {
        return Objects.hash(name, age);
    }
}
```

## Eclipse操作ガイド

### クラスの作成

1. プロジェクト「JavaCollections_Day2」を右クリックします。
2. 「新規」→「クラス」を選択します。
3. 「パッケージ」に、雛形コードの1行目の `package` のあとの名前（例：`collections.list`）を入力します。
4. 「名前」に作成するクラス名（例：`CollectionDemo`）を入力します。
5. 「public static void main(String[] args)」にチェックを入れます。
6. 「完了」をクリックしてクラスを作成します。

### hashCode()とequals()の自動生成

1. クラスのエディタ内で右クリックします。
2. 「ソース」→「hashCode() および equals() の生成...」を選択します。
3. ハッシュコードと等価性の判定に使用するフィールドを選択します。
4. 「生成」をクリックして生成します。

### コレクションの操作とデバッグ

1. コレクションを操作するコードを記述します。
2. ブレークポイントを設定します（行番号の左側をダブルクリック）。
3. 右クリックして「デバッグ」→「Java アプリケーション」を選択します。
4. デバッグパースペクティブで変数の値を確認します。
5. 「ステップオーバー」（F6）などのボタンで実行を制御します。

## コア演習（必須）

### 演習1: リスト操作の基本と応用（難易度：基本）

#### 課題
社員情報を管理するためのリストを作成し、以下の操作を行うプログラムを作成してください：
1. 社員情報の追加
2. 社員情報の検索（名前の部分一致。指定した文字列を名前に含む社員を、全員見つける）
3. 社員情報の更新
4. 社員情報の削除
5. 全社員情報の表示

#### 雛形コード
以下のクラスを作成してください：

```java
package collections.list;

import java.util.ArrayList;
import java.util.List;

/**
 * 社員情報を表すクラス
 */
class Employee {
    private int id;
    private String name;
    private String department;
    private int salary;
    
    public Employee(int id, String name, String department, int salary) {
        this.id = id;
        this.name = name;
        this.department = department;
        this.salary = salary;
    }
    
    // ゲッターとセッター
    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getDepartment() { return department; }
    public void setDepartment(String department) { this.department = department; }
    public int getSalary() { return salary; }
    public void setSalary(int salary) { this.salary = salary; }
    
    @Override
    public String toString() {
        return "Employee [id=" + id + ", name=" + name + ", department=" + department + ", salary=" + salary + "]";
    }
}

/**
 * 社員情報を管理するクラス
 */
public class EmployeeManager {
    private List<Employee> employees;
    
    public EmployeeManager() {
        this.employees = new ArrayList<>();
    }
    
    /**
     * 社員情報を追加します。
     * 
     * @param employee 追加する社員情報
     */
    public void addEmployee(Employee employee) {
        // TODO: ここに処理を実装
        // ヒント: Listのaddメソッドを使用
    }
    
    /**
     * 名前の部分一致で社員情報を検索します。
     * 
     * @param name 名前に含まれる文字列（部分一致。例：「田」なら山田太郎と田中美咲が見つかる）
     * @return 見つかった社員情報のリスト（見つからない場合は空のリスト）
     */
    public List<Employee> findEmployeesByName(String name) {
        // TODO: ここに処理を実装
        // ヒント1: 新しいArrayListを作成して結果を格納
        // ヒント2: employeesリストをループで回し、名前に引数の文字列を含む社員を結果リストに追加（Stringのcontainsメソッドを使用）
        return null; // 仮の戻り値
    }
    
    /**
     * 社員IDで社員情報を検索します。
     * 
     * @param id 検索する社員のID
     * @return 見つかった社員情報（見つからない場合はnull）
     */
    public Employee findEmployeeById(int id) {
        // TODO: ここに処理を実装
        // ヒント: employeesリストをループで回し、IDが一致する社員を返す
        return null; // 仮の戻り値
    }
    
    /**
     * 社員情報を更新します。
     * 
     * @param id 更新する社員のID
     * @param name 新しい名前（nullの場合は更新しない）
     * @param department 新しい部署（nullの場合は更新しない）
     * @param salary 新しい給与（0以下の場合は更新しない）
     * @return 更新が成功したかどうか
     */
    public boolean updateEmployee(int id, String name, String department, int salary) {
        // TODO: ここに処理を実装
        // ヒント1: findEmployeeByIdメソッドを使用して社員を検索
        // ヒント2: 見つかった場合は、nullでない引数の値で社員情報を更新
        return false; // 仮の戻り値
    }
    
    /**
     * 社員情報を削除します。
     * 
     * @param id 削除する社員のID
     * @return 削除が成功したかどうか
     */
    public boolean removeEmployee(int id) {
        // TODO: ここに処理を実装
        // ヒント1: findEmployeeByIdメソッドを使用して社員を検索
        // ヒント2: 見つかった場合は、Listのremoveメソッドで削除
        return false; // 仮の戻り値
    }
    
    /**
     * 全社員情報を表示します。
     */
    public void displayAllEmployees() {
        // TODO: ここに処理を実装
        // ヒント: employeesリストをループで回し、各社員情報を表示
    }
    
    public static void main(String[] args) {
        EmployeeManager manager = new EmployeeManager();
        
        // 社員情報の追加
        manager.addEmployee(new Employee(1, "山田太郎", "営業部", 350000));
        manager.addEmployee(new Employee(2, "佐藤花子", "総務部", 320000));
        manager.addEmployee(new Employee(3, "鈴木一郎", "開発部", 400000));
        manager.addEmployee(new Employee(4, "田中美咲", "営業部", 380000));
        manager.addEmployee(new Employee(5, "伊藤健太", "開発部", 420000));
        
        // 全社員情報の表示
        System.out.println("===== 全社員情報 =====");
        manager.displayAllEmployees();
        
        // 名前による検索
        System.out.println("\n===== 名前に「田」を含む社員 =====");
        List<Employee> foundEmployees = manager.findEmployeesByName("田");
        for (Employee emp : foundEmployees) {
            System.out.println(emp);
        }
        
        // 社員情報の更新
        System.out.println("\n===== 社員ID 3の給与を更新 =====");
        boolean updated = manager.updateEmployee(3, null, null, 450000);
        System.out.println("更新結果: " + updated);
        
        // 更新後の社員情報を表示
        Employee updatedEmployee = manager.findEmployeeById(3);
        if (updatedEmployee != null) {
            System.out.println(updatedEmployee);
        }
        
        // 社員情報の削除
        System.out.println("\n===== 社員ID 2を削除 =====");
        boolean removed = manager.removeEmployee(2);
        System.out.println("削除結果: " + removed);
        
        // 削除後の全社員情報を表示
        System.out.println("\n===== 削除後の全社員情報 =====");
        manager.displayAllEmployees();
    }
}
```

#### 実装ヒント
1. `addEmployee`メソッドでは、`List`の`add`メソッドを使用して社員情報を追加します。
2. `findEmployeesByName`メソッドでは、新しい`ArrayList`を作成し、名前に指定された文字列を含む社員を追加して返します（部分一致）。文字列を含むかどうかは、`String`の`contains`メソッドで調べます。「田」で検索すると、山田太郎と田中美咲の2人が見つかります。該当する社員がいないときは、`null`ではなく空のリストを返します。
3. `findEmployeeById`メソッドでは、`for`ループで社員リストを走査し、IDが一致する社員を返します。
4. `updateEmployee`メソッドでは、`findEmployeeById`メソッドで社員を検索し、見つかった場合は情報を更新します。
5. `removeEmployee`メソッドでは、`findEmployeeById`メソッドで社員を検索し、見つかった場合は`List`の`remove`メソッドで削除します。
6. `displayAllEmployees`メソッドでは、`for`ループで社員リストを走査し、各社員情報を表示します。

### 演習2: セットとマップの活用（難易度：応用）

#### 課題
商品情報を管理するためのシステムを作成してください。以下の機能を実装してください：
1. 商品カテゴリの管理（重複なし、ソート済み）
2. 商品情報の管理（商品コードをキーとする）
3. カテゴリ別の商品一覧の取得
4. 価格帯による商品の検索

#### 雛形コード
以下のクラスを作成してください：

```java
package collections.setmap;

import java.util.*;

/**
 * 商品情報を表すクラス
 */
class Product {
    private String code;
    private String name;
    private String category;
    private int price;
    
    public Product(String code, String name, String category, int price) {
        this.code = code;
        this.name = name;
        this.category = category;
        this.price = price;
    }
    
    // ゲッター
    public String getCode() { return code; }
    public String getName() { return name; }
    public String getCategory() { return category; }
    public int getPrice() { return price; }
    
    @Override
    public String toString() {
        return "Product [code=" + code + ", name=" + name + ", category=" + category + ", price=" + price + "]";
    }
}

/**
 * 商品情報を管理するクラス
 */
public class ProductManager {
    private Set<String> categories;  // 商品カテゴリのセット
    private Map<String, Product> products;  // 商品コードをキーとする商品マップ
    private Map<String, List<Product>> productsByCategory;  // カテゴリ別の商品リスト
    
    public ProductManager() {
        // TODO: ここに初期化処理を実装
        // ヒント1: categoriesはTreeSetで初期化（ソート済みのセット）
        // ヒント2: productsはHashMapで初期化
        // ヒント3: productsByCategoryはHashMapで初期化
    }
    
    /**
     * 商品を追加します。
     * 
     * @param product 追加する商品
     * @return 追加が成功したかどうか（既に同じ商品コードが存在する場合はfalse）
     */
    public boolean addProduct(Product product) {
        // TODO: ここに処理を実装
        // ヒント1: 既に同じ商品コードが存在する場合はfalseを返す
        // ヒント2: 商品を追加する際に、カテゴリをcategoriesに追加
        // ヒント3: 商品をproductsに追加
        // ヒント4: 商品をproductsByCategoryの対応するリストに追加
        return false; // 仮の戻り値
    }
    
    /**
     * 商品コードで商品を検索します。
     * 
     * @param code 検索する商品コード
     * @return 見つかった商品（見つからない場合はnull）
     */
    public Product findProductByCode(String code) {
        // TODO: ここに処理を実装
        // ヒント: Mapのgetメソッドを使用
        return null; // 仮の戻り値
    }
    
    /**
     * すべての商品カテゴリを取得します。
     * 
     * @return ソート済みの商品カテゴリのセット
     */
    public Set<String> getAllCategories() {
        // TODO: ここに処理を実装
        // ヒント: categoriesをそのまま返す
        return null; // 仮の戻り値
    }
    
    /**
     * 指定されたカテゴリの商品一覧を取得します。
     * 
     * @param category 取得するカテゴリ
     * @return カテゴリに属する商品のリスト（カテゴリが存在しない場合は空のリスト）
     */
    public List<Product> getProductsByCategory(String category) {
        // TODO: ここに処理を実装
        // ヒント1: productsByCategoryから指定されたカテゴリの商品リストを取得
        // ヒント2: カテゴリが存在しない場合は空のリストを返す
        return null; // 仮の戻り値
    }
    
    /**
     * 指定された価格範囲の商品を検索します。
     * 
     * @param minPrice 最小価格（この価格以上）
     * @param maxPrice 最大価格（この価格以下）
     * @return 価格範囲内の商品のリスト
     */
    public List<Product> findProductsByPriceRange(int minPrice, int maxPrice) {
        // TODO: ここに処理を実装
        // ヒント1: 新しいArrayListを作成して結果を格納
        // ヒント2: productsの値（商品）をループで回し、価格範囲内の商品を結果リストに追加
        return null; // 仮の戻り値
    }
    
    /**
     * すべての商品情報を表示します。
     */
    public void displayAllProducts() {
        // TODO: ここに処理を実装
        // ヒント: productsの値（商品）をループで回し、各商品情報を表示
    }
    
    public static void main(String[] args) {
        ProductManager manager = new ProductManager();
        
        // 商品の追加
        manager.addProduct(new Product("P001", "ノートパソコン", "電化製品", 120000));
        manager.addProduct(new Product("P002", "デスクトップPC", "電化製品", 150000));
        manager.addProduct(new Product("P003", "スマートフォン", "電化製品", 80000));
        manager.addProduct(new Product("P004", "コーヒーメーカー", "キッチン", 15000));
        manager.addProduct(new Product("P005", "電子レンジ", "キッチン", 30000));
        manager.addProduct(new Product("P006", "テレビ", "電化製品", 200000));
        manager.addProduct(new Product("P007", "冷蔵庫", "キッチン", 180000));
        manager.addProduct(new Product("P008", "洗濯機", "家電", 100000));
        manager.addProduct(new Product("P009", "掃除機", "家電", 50000));
        
        // すべての商品情報を表示
        System.out.println("===== すべての商品情報 =====");
        manager.displayAllProducts();
        
        // すべてのカテゴリを表示
        System.out.println("\n===== すべてのカテゴリ =====");
        Set<String> categories = manager.getAllCategories();
        for (String category : categories) {
            System.out.println(category);
        }
        
        // カテゴリ別の商品一覧を表示
        System.out.println("\n===== カテゴリ別の商品一覧 =====");
        for (String category : categories) {
            System.out.println("【" + category + "】");
            List<Product> categoryProducts = manager.getProductsByCategory(category);
            for (Product product : categoryProducts) {
                System.out.println("  " + product);
            }
        }
        
        // 価格帯による商品検索
        System.out.println("\n===== 価格帯による商品検索（50,000円～150,000円） =====");
        List<Product> priceRangeProducts = manager.findProductsByPriceRange(50000, 150000);
        for (Product product : priceRangeProducts) {
            System.out.println(product);
        }
        
        // 商品コードによる検索
        System.out.println("\n===== 商品コードによる検索（P005） =====");
        Product foundProduct = manager.findProductByCode("P005");
        if (foundProduct != null) {
            System.out.println(foundProduct);
        } else {
            System.out.println("商品が見つかりませんでした。");
        }
    }
}
```

#### 実装ヒント
1. コンストラクタでは、`categories`を`TreeSet`で初期化し、`products`と`productsByCategory`を`HashMap`で初期化します。
2. `addProduct`メソッドでは、商品コードが既に存在するかチェックし、存在しない場合のみ追加します。また、カテゴリを`categories`に追加し、商品を`products`と`productsByCategory`に追加します。
3. `findProductByCode`メソッドでは、`Map`の`get`メソッドを使用して商品を検索します。
4. `getAllCategories`メソッドでは、`categories`をそのまま返します。
5. `getProductsByCategory`メソッドでは、`productsByCategory`から指定されたカテゴリの商品リストを取得します。カテゴリが存在しない場合は空のリストを返します。
6. `findProductsByPriceRange`メソッドでは、新しい`ArrayList`を作成し、価格範囲内の商品を追加して返します。
7. `displayAllProducts`メソッドでは、`products`の値（商品）をループで回し、各商品情報を表示します。

### 演習3: コレクション選択の実践（難易度：応用）

#### 課題

次の4つの要件に合うコレクションを、**自分で選んでから** 実装します。

| 要件 | 重複は？ | 順番は？ | 選ぶ型 | 理由 |
|---|---|---|---|---|
| 1. ユーザーIDを登録する。同じIDは、2回登録できないようにする | | | | |
| 2. 最近開いたドキュメントを、10件まで覚えておく。同じものをもう一度開いたら、いちばん新しい扱いにする。11件目が来たら、いちばん古いものを消す | | | | |
| 3. 文章の中に、どの単語が何回出てくるかを数える | | | | |
| 4. タスクを、入れた順ではなく、優先度の高いものから取り出す | | | | |

**進め方**

1. 上の表をメモに写し、コードを書く前に、空いている列を埋めます。迷ったら、「基本概念の解説」に戻って選びます。
2. 雛形の `// TODO:` を埋めて実行し、要件のとおりに動くことを確かめます。
3. 動かしてみて、選んだ型を変えたくなったら、変えてかまいません。変えた理由も書きます。

#### 雛形コード
以下のクラスを作成してください：

```java
package collections.selection;

import java.util.*;

/**
 * 様々なシナリオに対して最適なコレクションを選択するデモクラス
 */
public class CollectionSelectionDemo {
    
    /**
     * ユーザーIDの一意性を保証するためのコレクションを実装します。
     */
    public static void uniqueUserIds() {
        System.out.println("===== ユーザーIDの一意性を保証する =====");
        
        // TODO: ここに処理を実装
        // 1. 表で選んだコレクションを作る
        // 2. いくつかのユーザーIDを追加し、同じIDをもう一度追加してみる
        // 3. 結果を表示し、同じIDが1つしか入っていないことを確かめる
        
        // 選択理由の説明
        System.out.println("\n【選択理由】");
        System.out.println("（選んだ型）を選択しました。理由は...");
        // TODO: ここに選択理由を記述
    }
    
    /**
     * 最近アクセスした10件のドキュメントを履歴として保持するコレクションを実装します。
     */
    public static void recentDocuments() {
        System.out.println("\n===== 最近アクセスした10件のドキュメント =====");
        
        // TODO: ここに処理を実装
        // 1. 表で選んだコレクションを作る
        // 2. ドキュメントを12件開き、そのあと、残っている中でいちばん古いものを、もう一度開く
        // 3. 結果を表示し、新しい10件だけが残っていることと、開き直したものが最新になったことを確かめる
        
        // 選択理由の説明
        System.out.println("\n【選択理由】");
        System.out.println("（選んだ型）を選択しました。理由は...");
        // TODO: ここに選択理由を記述
    }
    
    /**
     * 単語の出現回数をカウントするコレクションを実装します。
     */
    public static void wordFrequencyCounter() {
        System.out.println("\n===== 単語の出現回数をカウント =====");
        
        // サンプルテキスト
        String text = "Java is a programming language. Java is widely used. Programming in Java is fun.";
        
        // TODO: ここに処理を実装
        // 1. 表で選んだコレクションを作る
        // 2. テキストを単語に分割し、単語ごとに出現回数を数える
        // 3. 結果を表示する
        
        // 選択理由の説明
        System.out.println("\n【選択理由】");
        System.out.println("（選んだ型）を選択しました。理由は...");
        // TODO: ここに選択理由を記述
    }
    
    /**
     * 優先度付きのタスクキューを実装します。
     */
    public static void priorityTaskQueue() {
        System.out.println("\n===== 優先度付きのタスクキュー =====");
        
        // TODO: ここに処理を実装
        // 1. 表で選んだコレクションを作る
        // 2. いくつかのタスクを、優先度の順番とは違う順番で追加する
        // 3. タスクを1つずつ取り出し、優先度の高い順に出てくることを確かめる
        
        // 選択理由の説明
        System.out.println("\n【選択理由】");
        System.out.println("（選んだ型）を選択しました。理由は...");
        // TODO: ここに選択理由を記述
    }
    
    public static void main(String[] args) {
        uniqueUserIds();
        recentDocuments();
        wordFrequencyCounter();
        priorityTaskQueue();
    }
}
```

#### 実装ヒント

<details markdown="1">
<summary>表に、選んだ型と理由を書いたら開く</summary>

1. `uniqueUserIds`メソッドでは、`HashSet`を使用してユーザーIDの一意性を保証します。`HashSet`は重複を許可せず、追加・検索が高速（O(1)）であるため、一意性を保証する用途に適しています。
2. `recentDocuments`メソッドでは、`LinkedHashMap`を使用して最近アクセスしたドキュメントを保持します。アクセス順序モードを有効にし、サイズが10を超えたら最も古いエントリを削除するようにします。
3. `wordFrequencyCounter`メソッドでは、`HashMap`を使用して単語の出現回数をカウントします。単語をキー、出現回数を値として格納します。
4. `priorityTaskQueue`メソッドでは、`PriorityQueue`を使用して優先度付きのタスクキューを実装します。タスクの優先度に基づいてタスクを取り出せるようにします。

</details>

## 発展演習（オプション）

### 発展演習1: パフォーマンス比較（難易度：発展）

#### 課題
異なるコレクション（ArrayList, LinkedList, HashSet, TreeSet）のパフォーマンスを比較するプログラムを作成してください。以下の操作について、各コレクションの実行時間を計測し、結果を比較してください：

1. 要素の追加（10万件）
2. 要素の検索（存在する要素と存在しない要素を、それぞれ1,000回）
3. 要素の削除（先頭、中間、末尾から、それぞれ1,000個）
4. 要素の走査

検索や削除は、1回だけではほぼ0msになり、差が分かりません。そこで、どのコレクションでも同じ回数だけ繰り返し、まとめた時間を比べます。時間は `System.nanoTime()`（ナノ秒。100万ナノ秒＝1ms）で測り、小数付きのミリ秒で表示します。

**計測の条件**

- 要素を入れる準備は、計測の前に済ませます。削除すると中身が減るので、削除の計測では、位置を変えるたびに10万件のコレクションを作り直します。
- 検索で見つかった数、削除した値の合計、残りの件数を表示し、同じ量の処理をしたことを確かめます。
- `HashSet` と `TreeSet` には「何番目」を指定して削除するメソッドがありません。`List` の中間の削除で消えるものと同じ1,000個の値を指定して削除します。
- 同じ計測を3回繰り返します。Java は、実行中によく使う処理を速い形に変換するので、1回目だけ遅くなることがあります。ほかのアプリの動きなどでも、時間は毎回変わります。

#### 雛形コード
以下のクラスを作成してください：

```java
package collections.performance;

import java.util.*;

/**
 * 異なるコレクションのパフォーマンスを比較するクラス
 */
public class CollectionPerformanceComparison {
    
    private static final int NUM_ELEMENTS = 100000;
    private static final int SEARCH_COUNT = 1000;  // 検索を繰り返す回数
    private static final int REMOVE_COUNT = 1000;  // 削除する個数
    private static final int ROUNDS = 3;           // 全部の計測を繰り返す回数

    /**
     * ナノ秒を、小数付きのミリ秒の文字列に変換します。
     */
    private static String formatMillis(long nanos) {
        return String.format("%.3f", nanos / 1_000_000.0);
    }

    /**
     * firstValueから1ずつ増やした値をSEARCH_COUNT回検索し、見つかった数を返します。
     */
    private static int countFound(Collection<Integer> collection, int firstValue) {
        int found = 0;
        for (int i = 0; i < SEARCH_COUNT; i++) {
            if (collection.contains(firstValue + i)) {
                found++;
            }
        }
        return found;
    }

    /**
     * 先頭の要素をREMOVE_COUNT個削除し、削除した値の合計を返します。
     */
    private static long removeFirst(List<Integer> list) {
        long removedSum = 0;
        for (int i = 0; i < REMOVE_COUNT; i++) {
            removedSum += list.remove(0);
        }
        return removedSum;
    }

    // TODO: removeFirstと同じ形で、次の3つのメソッドを実装
    // removeMiddle(List<Integer> list): 毎回、その時点の中間（list.size() / 2）を削除
    // removeLast(List<Integer> list): 毎回、その時点の末尾（list.size() - 1）を削除
    // removeValues(Set<Integer> set, int firstValue): firstValueから1ずつ増やした値を削除
    //   （Setのremoveは、削除できたかどうかをbooleanで返す。trueのときだけ、その値を合計に足す）
    
    /**
     * 要素の追加のパフォーマンスを計測します。
     */
    public static void testAddPerformance() {
        System.out.println("===== 要素の追加のパフォーマンス比較 =====");
        
        // ArrayList
        long startTime = System.nanoTime();
        List<Integer> arrayList = new ArrayList<>();
        for (int i = 0; i < NUM_ELEMENTS; i++) {
            arrayList.add(i);
        }
        long endTime = System.nanoTime();
        System.out.println("ArrayList: " + formatMillis(endTime - startTime) + "ms");
        
        // TODO: LinkedList, HashSet, TreeSetについても同様に計測
        // ヒント: 上記のArrayListと同様のコードを各コレクションに対して実装
    }
    
    /**
     * 要素の検索のパフォーマンスを計測します。
     */
    public static void testSearchPerformance() {
        System.out.println("\n===== 要素の検索のパフォーマンス比較 =====");
        
        // コレクションの準備
        List<Integer> arrayList = new ArrayList<>();
        List<Integer> linkedList = new LinkedList<>();
        Set<Integer> hashSet = new HashSet<>();
        Set<Integer> treeSet = new TreeSet<>();
        
        for (int i = 0; i < NUM_ELEMENTS; i++) {
            arrayList.add(i);
            linkedList.add(i);
            hashSet.add(i);
            treeSet.add(i);
        }
        
        // 存在する要素の検索
        System.out.println("--- 存在する要素の検索 ---");
        
        // ArrayList
        long startTime = System.nanoTime();
        int found = countFound(arrayList, NUM_ELEMENTS / 2);
        long endTime = System.nanoTime();
        System.out.println("ArrayList: " + formatMillis(endTime - startTime) + "ms, 見つかった数: " + found);
        
        // TODO: LinkedList, HashSet, TreeSetについても同様に計測
        // ヒント: 上記のArrayListと同様のコードを各コレクションに対して実装
        
        // 存在しない要素の検索
        System.out.println("--- 存在しない要素の検索 ---");
        
        // TODO: 各コレクションで存在しない要素の検索を計測
        // ヒント: countFoundに、最初の値としてNUM_ELEMENTS + 1を渡す（見つかった数は0になる）
    }
    
    /**
     * 要素の削除のパフォーマンスを計測します。
     */
    public static void testRemovePerformance() {
        System.out.println("\n===== 要素の削除のパフォーマンス比較 =====");
        
        // TODO: ここに処理を実装
        // ヒント1: 計測を始める前に、新しいコレクションを作り、NUM_ELEMENTS件の要素を追加
        // ヒント2: ArrayListとLinkedListは、removeFirst・removeMiddle・removeLastの時間を別々に計測
        //          （位置を変えるたびに、ヒント1の準備からやり直す）
        // ヒント3: HashSetとTreeSetは、removeValuesの時間を計測
        //          （最初の値は NUM_ELEMENTS / 2 - REMOVE_COUNT / 2。Listの中間の削除と同じ値が消える）
        // ヒント4: 時間、削除した値の合計、残りの件数（size()）を表示
    }
    
    /**
     * 要素の走査のパフォーマンスを計測します。
     */
    public static void testIterationPerformance() {
        System.out.println("\n===== 要素の走査のパフォーマンス比較 =====");
        
        // TODO: ここに処理を実装
        // ヒント1: 各コレクションに要素を追加
        // ヒント2: for-each文で全要素を足し、その実行時間を計測（合計はintの上限を超えるので、longの変数に入れる）
        // ヒント3: 時間と合計を表示
    }
    
    public static void main(String[] args) {
        for (int round = 1; round <= ROUNDS; round++) {
            System.out.println("\n########## " + round + "回目 ##########");
            testAddPerformance();
            testSearchPerformance();
            testRemovePerformance();
            testIterationPerformance();
        }
        
        System.out.println("\n===== 考察 =====");
        // TODO: ここに結果の考察を記述
        // ヒント1: 3回とも同じ傾向だった差を、各コレクションの特性と関連付けて考察
        // ヒント2: 差が見えない操作や、回によって速い方が入れ替わる操作は、そのとおりに書く
    }
}
```

#### 実装ヒント
1. `testAddPerformance`メソッドでは、各コレクションに対して同じ数の要素を追加し、実行時間を計測します。
2. `testSearchPerformance`メソッドでは、`countFound`を使い、どのコレクションでも同じ1,000個の値を検索します。見つかった数は、存在する要素なら1000、存在しない要素なら0になります。
3. `testRemovePerformance`メソッドでは、`List`は位置、`Set`は値を指定して、1,000個ずつ削除します。
   - `List<Integer>`の`remove`に`int`を渡すと、値ではなく **位置** の指定になります。1つ削除するたびに後ろの要素の位置がずれるので、中間と末尾の位置は、毎回`size()`から計算します。
   - 残りの件数は、どれも99000になります。削除した値の合計は、`List`の中間の削除と、`Set`の削除で同じになります。違うときは、削除する位置か値を見直します。
4. `testIterationPerformance`メソッドでは、各コレクションに対して全要素を走査し、実行時間を計測します。
5. 最後に、3回の結果を見比べて考察します。どの回でも大きな差があれば、コレクションの特性と結び付けて説明します。どちらもごく短い時間のときや、速い方が回によって入れ替わるときは、「この件数と回数では、差があるとは言えない」と書いてかまいません。

### 発展演習2: LRUキャッシュの実装（難易度：発展）

#### 課題
LRU（Least Recently Used）キャッシュを実装してください。LRUキャッシュは、最も長い間使われていない項目が削除される仕組みのキャッシュです。以下の機能を持つLRUキャッシュを実装してください：

1. キャッシュの最大サイズを指定できる
2. キーによる値の取得（get）
3. キーと値のペアの追加（put）
4. キャッシュが最大サイズに達した場合、最も長い間使われていない項目を削除

#### 雛形コード
以下のクラスを作成してください：

```java
package collections.cache;

import java.util.*;

/**
 * LRU（Least Recently Used）キャッシュの実装
 * 
 * @param <K> キーの型
 * @param <V> 値の型
 */
public class LRUCache<K, V> {
    
    private final int capacity;  // キャッシュの最大容量
    private Map<K, V> cache;     // キャッシュの実体
    
    /**
     * コンストラクタ
     * 
     * @param capacity キャッシュの最大容量
     */
    public LRUCache(int capacity) {
        this.capacity = capacity;
        // TODO: ここにキャッシュの初期化処理を実装
        // ヒント: LinkedHashMapを使用し、アクセス順序モードを有効にする
    }
    
    /**
     * キーに対応する値を取得します。
     * 
     * @param key キー
     * @return 値（キーが存在しない場合はnull）
     */
    public V get(K key) {
        // TODO: ここに処理を実装
        // ヒント: キャッシュからキーに対応する値を取得
        // 注意: getメソッドを呼び出すと、そのキーが最近使用されたことになる
        return null; // 仮の戻り値
    }
    
    /**
     * キーと値のペアをキャッシュに追加します。
     * 
     * @param key キー
     * @param value 値
     */
    public void put(K key, V value) {
        // TODO: ここに処理を実装
        // ヒント1: キャッシュにキーと値のペアを追加
        // ヒント2: キャッシュが最大容量に達した場合、最も長い間使われていない項目が自動的に削除される
    }
    
    /**
     * キャッシュの現在のサイズを取得します。
     * 
     * @return キャッシュのサイズ
     */
    public int size() {
        // TODO: ここに処理を実装
        // ヒント: キャッシュのサイズを返す
        return 0; // 仮の戻り値
    }
    
    /**
     * キャッシュの内容を表示します。
     */
    public void display() {
        // TODO: ここに処理を実装
        // ヒント: キャッシュの内容を表示（キーと値のペア）
    }
    
    public static void main(String[] args) {
        // LRUキャッシュのテスト（容量3）
        LRUCache<String, String> cache = new LRUCache<>(3);
        
        // キャッシュにデータを追加
        cache.put("key1", "value1");
        cache.put("key2", "value2");
        cache.put("key3", "value3");
        
        System.out.println("===== 初期状態 =====");
        cache.display();
        
        // key1にアクセス（最近使用した項目になる）
        System.out.println("\n===== key1にアクセス =====");
        System.out.println("key1の値: " + cache.get("key1"));
        cache.display();
        
        // 新しい項目を追加（最大容量を超えるため、最も長い間使われていない項目が削除される）
        System.out.println("\n===== 新しい項目を追加 =====");
        cache.put("key4", "value4");
        cache.display();
        
        // 存在しないキーにアクセス
        System.out.println("\n===== 存在しないキーにアクセス =====");
        System.out.println("key2の値: " + cache.get("key2"));  // key2は削除されているはず
        cache.display();
        
        // 既存のキーに新しい値を設定
        System.out.println("\n===== 既存のキーに新しい値を設定 =====");
        cache.put("key1", "new-value1");
        cache.display();
    }
}
```

#### 実装ヒント
1. `LinkedHashMap`を使用して、アクセス順序モードを有効にします。これにより、最も長い間使われていない項目を簡単に特定できます。
2. `LinkedHashMap`のコンストラクタで、第3引数に`true`を指定することでアクセス順序モードを有効にします。
3. `LinkedHashMap`のサブクラスを作成し、`removeEldestEntry`メソッドをオーバーライドして、キャッシュが最大容量に達した場合に最も古い項目を削除するようにします。
4. `get`メソッドでは、キャッシュからキーに対応する値を取得します。このメソッドを呼び出すと、そのキーが最近使用されたことになります。
5. `put`メソッドでは、キャッシュにキーと値のペアを追加します。キャッシュが最大容量に達した場合、最も長い間使われていない項目が自動的に削除されます。

## 作業の保存と提出

演習が終わったら、Day1 と同じように、コミットしてプッシュし、プルリクエストを作ります。

```
cd /d C:\work\training
git status
git add JavaCollections_Day2
git commit -m "Day2 コレクションの演習"
git push -u origin day02
```

## 解説と補足

### コレクション選択の重要性

適切なコレクションを選択することは、アプリケーションのパフォーマンスと可読性に大きな影響を与えます。以下の点を考慮して、最適なコレクションを選択することが重要です：

1. **データの特性**：
   - 順序が重要か？
   - 重複を許可するか？
   - キーと値のペアが必要か？
   - 要素の挿入/削除が頻繁に行われるか？

2. **操作の種類と頻度**：
   - 検索が多いか？
   - 挿入/削除が多いか？
   - ランダムアクセスが必要か？
   - イテレーション（走査）が頻繁に行われるか？

3. **パフォーマンス要件**：
   - 時間計算量（Big O）
   - 空間計算量（メモリ使用量）
   - スケーラビリティ（データ量の増加に対する対応）

### コレクションの使い分け

#### Listの使い分け

- **ArrayList**：
  - ランダムアクセスが多い場合
  - 要素の追加/削除が主に末尾で行われる場合
  - メモリ効率が重要な場合

- **LinkedList**：
  - キューやスタックとして使用する場合
  - リストの先頭と末尾の操作が多い場合
  - 中間の挿入/削除が多いという理由だけでは選ばない。位置を探す時間（O(n)）も含めて、`ArrayList`と比べる

#### Setの使い分け

- **HashSet**：
  - 要素の追加/削除/検索が高速である必要がある場合
  - 要素の順序が重要でない場合
  - 重複を許可しない場合

- **LinkedHashSet**：
  - 要素の挿入順序を保持する必要がある場合
  - 要素の追加/削除/検索が高速である必要がある場合
  - 重複を許可しない場合

- **TreeSet**：
  - 要素をソートする必要がある場合
  - 範囲検索が必要な場合
  - 重複を許可しない場合

#### Mapの使い分け

- **HashMap**：
  - キーによる値の検索が高速である必要がある場合
  - キーの順序が重要でない場合
  - キーの重複を許可しない場合

- **LinkedHashMap**：
  - キーの挿入順序またはアクセス順序を保持する必要がある場合
  - キーによる値の検索が高速である必要がある場合
  - キーの重複を許可しない場合

- **TreeMap**：
  - キーをソートする必要がある場合
  - 範囲検索が必要な場合
  - キーの重複を許可しない場合

### パフォーマンスに関する考察

コレクションのパフォーマンスは、データ量や操作の種類によって大きく変わります。以下の点に注意することで、パフォーマンスを向上させることができます：

1. **適切な初期容量の設定**：
   - `ArrayList`や`HashMap`などのコレクションでは、初期容量を適切に設定することで、再割り当てのオーバーヘッドを減らすことができます。
   - 例：`new ArrayList<>(10000)`、`new HashMap<>(10000, 0.75f)`

2. **不要なボクシング/アンボクシングの回避**：
   - プリミティブ型の値をコレクションに格納する場合、ボクシング/アンボクシングのオーバーヘッドが発生します。
   - 大量のデータを扱う場合は、専用のコレクション（例：Trove、Eclipse Collections）の使用を検討してください。

3. **並列処理の活用**：
   - 大量のデータを処理する場合、`parallelStream()`などを使用して並列処理を行うことで、パフォーマンスを向上させることができます。
   - ただし、小さなデータセットでは、並列処理のオーバーヘッドが大きくなる場合があります。

### hashCode()とequals()の実装

`HashSet`や`HashMap`などのハッシュベースのコレクションでは、`hashCode()`と`equals()`メソッドが正しく実装されていることが重要です。以下の点に注意して実装してください：

1. **equals()メソッドのルール**：
   - 反射性：`x.equals(x)`は`true`
   - 対称性：`x.equals(y)`が`true`なら`y.equals(x)`も`true`
   - 推移性：`x.equals(y)`と`y.equals(z)`が`true`なら`x.equals(z)`も`true`
   - 一貫性：オブジェクトが変更されない限り、`equals()`の結果は一貫している
   - null参照：`x.equals(null)`は`false`

2. **hashCode()メソッドのルール**：
   - 一貫性：オブジェクトが変更されない限り、`hashCode()`の結果は一貫している
   - equals()との整合性：`x.equals(y)`が`true`なら`x.hashCode() == y.hashCode()`
   - 分散性：異なるオブジェクトのハッシュコードはできるだけ均等に分散されるべき

3. **実装例**：

   ```java
   @Override
   public boolean equals(Object obj) {
       if (this == obj) return true;
       if (obj == null || getClass() != obj.getClass()) return false;
       Person person = (Person) obj;
       return age == person.age && Objects.equals(name, person.name);
   }

   @Override
   public int hashCode() {
       return Objects.hash(name, age);
   }
   ```

## 今日のまとめ

冒頭の3つの依頼は、同じ記録から作るのに、合う入れ物が違いました。

| 依頼 | 決め手 | 合う入れ物 |
|---|---|---|
| A. 来た順に、全部残す | 重複してよく、順番が要る | `ArrayList` |
| B. 1人1回ずつ | 重複させない | `HashSet` |
| C. 人ごとの回数 | 「人」から「回数」を探す | `HashMap` |

入れ物を選ぶときは、クラスの名前から考えるのではなく、要件を次の順に読みます。

1. 同じものが2回入ってよいか
2. 順番は要るか。要るなら、入れた順か、使った順か、大きさや優先度の順か
3. 何を手がかりに取り出すか（何番目か、キーか、優先度か）

入れ物が要件に合っていると、「もう入っていないか」を探すような処理を、自分で書かなくて済みます。コードを読む人にも、`Set` と書いてあるだけで「重複しない」ことが伝わります。
